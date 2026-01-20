import sqlite3
from tkinter import simpledialog
from tkinter import *
from tkinter import ttk, filedialog, messagebox
import os

DB_PATH = "price_compare.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

root = Tk()
root.title("Сравнение цен товаров")
root.geometry("1000x500")
root.minsize(800, 400)

icon_path = "icon.ico"
if os.path.exists(icon_path):
    root.iconbitmap(icon_path)

for i in range(6):
    root.columnconfigure(i, weight=1)
root.rowconfigure(1, weight=1)

def load_shops(combobox):
    cursor.execute("SELECT shop_name FROM shops")
    shops = [row[0] for row in cursor.fetchall()]
    combobox['values'] = shops
    if shops:
        combobox.current(0)

def load_categories(combobox):
    cursor.execute("SELECT DISTINCT category FROM products")
    categories = [row[0] for row in cursor.fetchall()]
    combobox['values'] = categories
    if categories:
        combobox.current(0)

def add_shop():
    new_shop = simpledialog.askstring("Новый магазин", "Введите название магазина:")
    if new_shop:
        try:
            cursor.execute("INSERT INTO shops (shop_name) VALUES (?)", (new_shop,))
            conn.commit()
            load_shops(shop_list_add)
        except sqlite3.IntegrityError:
            messagebox.showerror("Ошибка", "Магазин с таким именем уже существует!")

def add_category():
    new_cat = simpledialog.askstring("Новая категория", "Введите название категории:")
    if new_cat:
        cursor.execute("INSERT INTO products (product_name, category) VALUES (?, ?)", ("Новый товар", new_cat))
        conn.commit()
        load_categories(category_list_add)

def add_product():
    shop_name = shop_list_add.get()
    category = category_list_add.get()
    product_name = product_entry.get()
    price_value = price_entry.get()
    image_path = image_path_var.get()

    if not all([shop_name, category, product_name, price_value, image_path]):
        messagebox.showwarning("Ошибка", "Заполните все поля!")
        return

    cursor.execute("SELECT shop_id FROM shops WHERE shop_name=?", (shop_name,))
    shop_id = cursor.fetchone()[0]

    cursor.execute("SELECT product_id FROM products WHERE product_name=?", (product_name,))
    prod = cursor.fetchone()
    if prod:
        product_id = prod[0]
    else:
        cursor.execute("INSERT INTO products (product_name, category) VALUES (?, ?)", (product_name, category))
        product_id = cursor.lastrowid

    cursor.execute("INSERT INTO images (image_path, shop_id) VALUES (?, ?)", (image_path, shop_id))
    image_id = cursor.lastrowid

    cursor.execute("INSERT INTO prices (product_id, image_id, price) VALUES (?, ?, ?)", (product_id, image_id, float(price_value)))
    conn.commit()
    messagebox.showinfo("Успех", "Товар добавлен!")
    add_win.destroy()
    show_products()

def select_image():
    file_path = filedialog.askopenfilename(filetypes=[("Изображения", "*.jpg *.jpeg *.png *.webp")])
    if file_path:
        image_path_var.set(file_path)

def show_products(event=None):
    for row in tree.get_children():
        tree.delete(row)
    selected_category = category_filter.get()
    sort_order = sort_filter.get()
    order_by = "ASC" if sort_order == "Сначала дешевле" else "DESC"
    cursor.execute(f"""
        SELECT pr.product_id, pr.product_name, sh.shop_name, prc.price, img.image_path, pr.category
        FROM prices prc
        JOIN products pr ON prc.product_id = pr.product_id
        JOIN images img ON prc.image_id = img.image_id
        JOIN shops sh ON img.shop_id = sh.shop_id
        WHERE pr.category=?
        ORDER BY prc.price {order_by}
    """, (selected_category,))
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def open_add_window():
    global add_win, shop_list_add, category_list_add, product_entry, price_entry, image_path_var
    add_win = Toplevel(root)
    add_win.title("Добавить товар")
    add_win.geometry("500x300")
    add_win.minsize(400, 250)

    Label(add_win, text="Магазин").grid(row=0, column=0, padx=5, pady=5)
    shop_list_add = ttk.Combobox(add_win, state="readonly")
    shop_list_add.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    load_shops(shop_list_add)
    Button(add_win, text="Добавить магазин", command=add_shop).grid(row=0, column=2, padx=5, pady=5)

    Label(add_win, text="Категория").grid(row=1, column=0, padx=5, pady=5)
    category_list_add = ttk.Combobox(add_win, state="readonly")
    category_list_add.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
    load_categories(category_list_add)
    Button(add_win, text="Добавить категорию", command=add_category).grid(row=1, column=2, padx=5, pady=5)

    Label(add_win, text="Название товара").grid(row=2, column=0, padx=5, pady=5)
    product_entry = Entry(add_win)
    product_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

    Label(add_win, text="Цена (₽)").grid(row=3, column=0, padx=5, pady=5)
    price_entry = Entry(add_win)
    price_entry.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
    vcmd = add_win.register(lambda v: v=="" or v.replace(".","",1).isdigit())
    price_entry.config(validate="key", validatecommand=(vcmd, "%P"))

    Label(add_win, text="Изображение").grid(row=4, column=0, padx=5, pady=5)
    image_path_var = StringVar()
    Button(add_win, text="Выбрать изображение", command=select_image).grid(row=4, column=1, padx=5, pady=5, sticky="ew")
    Button(add_win, text="Добавить товар", command=add_product).grid(row=5, column=1, padx=5, pady=10)

    for i in range(3):
        add_win.columnconfigure(i, weight=1)

def open_edit_window():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Ошибка", "Выберите товар для изменения!")
        return
    item = tree.item(selected_item)
    product_id = item['values'][0]

    global edit_win, edit_shop, edit_category, edit_name, edit_price, edit_image
    edit_win = Toplevel(root)
    edit_win.title("Изменить товар")
    edit_win.geometry("500x300")

    cursor.execute("""
        SELECT pr.product_name, sh.shop_name, prc.price, img.image_path, pr.category, pr.product_id, prc.price_id, img.image_id
        FROM prices prc
        JOIN products pr ON prc.product_id = pr.product_id
        JOIN images img ON prc.image_id = img.image_id
        JOIN shops sh ON img.shop_id = sh.shop_id
        WHERE pr.product_id=?
    """, (product_id,))
    data = cursor.fetchone()
    name_val, shop_val, price_val, image_val, cat_val, product_id, price_id, image_id = data

    Label(edit_win, text="Магазин").grid(row=0, column=0, padx=5, pady=5)
    edit_shop = ttk.Combobox(edit_win, state="readonly")
    edit_shop.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    load_shops(edit_shop)
    edit_shop.set(shop_val)

    Label(edit_win, text="Категория").grid(row=1, column=0, padx=5, pady=5)
    edit_category = ttk.Combobox(edit_win, state="readonly")
    edit_category.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
    load_categories(edit_category)
    edit_category.set(cat_val)

    Label(edit_win, text="Название товара").grid(row=2, column=0, padx=5, pady=5)
    edit_name = Entry(edit_win)
    edit_name.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
    edit_name.insert(0, name_val)

    Label(edit_win, text="Цена (₽)").grid(row=3, column=0, padx=5, pady=5)
    edit_price = Entry(edit_win)
    edit_price.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
    edit_price.insert(0, str(price_val))
    vcmd = edit_win.register(lambda v: v=="" or v.replace(".","",1).isdigit())
    edit_price.config(validate="key", validatecommand=(vcmd, "%P"))

    Label(edit_win, text="Изображение").grid(row=4, column=0, padx=5, pady=5)
    edit_image = StringVar(value=image_val)
    Button(edit_win, text="Выбрать изображение", command=lambda: edit_image.set(filedialog.askopenfilename(filetypes=[("Изображения","*.jpg *.png *.jpeg *.webp")]))).grid(row=4, column=1, padx=5, pady=5, sticky="ew")

    def save_changes():
        new_name = edit_name.get()
        new_price = float(edit_price.get())
        new_shop = edit_shop.get()
        new_cat = edit_category.get()
        new_image = edit_image.get()

        cursor.execute("SELECT shop_id FROM shops WHERE shop_name=?", (new_shop,))
        new_shop_id = cursor.fetchone()[0]

        cursor.execute("UPDATE products SET product_name=?, category=? WHERE product_id=?", (new_name, new_cat, product_id))
        cursor.execute("UPDATE images SET image_path=?, shop_id=? WHERE image_id=?", (new_image, new_shop_id, image_id))
        cursor.execute("UPDATE prices SET price=? WHERE price_id=?", (new_price, price_id))
        conn.commit()
        edit_win.destroy()
        show_products()
        messagebox.showinfo("Успех", "Товар изменён!")

    Button(edit_win, text="Сохранить изменения", command=save_changes).grid(row=5, column=1, padx=5, pady=10)
    for i in range(2):
        edit_win.columnconfigure(i, weight=1)

# --- Удаление товара ---
def open_delete_window():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Ошибка", "Выберите товар для удаления!")
        return
    item = tree.item(selected_item)
    product_id = item['values'][0]

    confirm = messagebox.askyesno("Удалить товар", "Вы уверены, что хотите удалить выбранный товар?")
    if confirm:
        cursor.execute("SELECT image_id, price_id FROM prices JOIN images ON prices.image_id = images.image_id WHERE product_id=?", (product_id,))
        ids = cursor.fetchone()
        if ids:
            price_id, image_id = ids[1], ids[0]
            cursor.execute("DELETE FROM prices WHERE price_id=?", (price_id,))
            cursor.execute("DELETE FROM images WHERE image_id=?", (image_id,))
        cursor.execute("DELETE FROM products WHERE product_id=?", (product_id,))
        conn.commit()
        show_products()
        messagebox.showinfo("Успех", "Товар удалён!")

top_frame = Frame(root)
top_frame.grid(row=0, column=0, columnspan=6, sticky="ew", padx=5, pady=5)
top_frame.columnconfigure(1, weight=1)
top_frame.columnconfigure(3, weight=1)

Label(top_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5, sticky=W)
category_filter = ttk.Combobox(top_frame, state="readonly")
category_filter.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
load_categories(category_filter)
category_filter.bind("<<ComboboxSelected>>", show_products)

Label(top_frame, text="Сортировка по цене:").grid(row=0, column=2, padx=5, pady=5, sticky=W)
sort_filter = ttk.Combobox(top_frame, state="readonly", values=["Сначала дешевле", "Сначала дороже"])
sort_filter.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
sort_filter.current(0)
sort_filter.bind("<<ComboboxSelected>>", show_products)

Button(top_frame, text="Добавить товар", command=open_add_window).grid(row=0, column=4, padx=5, pady=5)
Button(top_frame, text="Изменить товар", command=open_edit_window).grid(row=0, column=5, padx=5, pady=5)
Button(top_frame, text="Удалить товар", command=open_delete_window).grid(row=0, column=6, padx=5, pady=5)

tree = ttk.Treeview(root, columns=("ID","Название", "Магазин", "Цена", "Изображение", "Категория"), show="headings")
tree.heading("ID", text="ID")
tree.heading("Название", text="Название")
tree.heading("Магазин", text="Магазин")
tree.heading("Цена", text="Цена (₽)")
tree.heading("Изображение", text="Изображение")
tree.heading("Категория", text="Категория")
tree.column("ID", width=40, anchor=CENTER)
tree.grid(row=1, column=0, columnspan=7, padx=5, pady=5, sticky="nsew")
root.rowconfigure(1, weight=1)

show_products()
root.mainloop()