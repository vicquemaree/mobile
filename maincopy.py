import sqlite3
from tkinter import simpledialog
from tkinter import *
from tkinter import ttk, filedialog, messagebox
import os

DB_PATH = "price_compare.db"

# --- Подключение к БД ---
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# --- Главный интерфейс ---
root = Tk()
root.title("Сравнение цен товаров")
root.geometry("900x500")  # начальный размер окна
root.minsize(700, 400)  # минимальный размер окна

# Установим иконку программы (укажи путь к своему .ico файлу)
icon_path = "icon.ico"
if os.path.exists(icon_path):
    root.iconbitmap(icon_path)

# --- Масштабируемость ---
for i in range(5):
    root.columnconfigure(i, weight=1)
root.rowconfigure(1, weight=1)


# --- Функции для загрузки магазинов и категорий ---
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


# --- Функции добавления магазинов и категорий ---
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


# --- Функция добавления товара ---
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

    cursor.execute("INSERT INTO prices (product_id, image_id, price) VALUES (?, ?, ?)",
                   (product_id, image_id, float(price_value)))
    conn.commit()
    messagebox.showinfo("Успех", "Товар добавлен!")
    add_win.destroy()
    show_products()


# --- Функция выбора изображения ---
def select_image():
    file_path = filedialog.askopenfilename(filetypes=[("Изображения", "*.jpg *.jpeg *.png *.webp")])
    if file_path:
        image_path_var.set(file_path)


# --- Функция отображения продуктов ---
def show_products(event=None):
    for row in tree.get_children():
        tree.delete(row)
    selected_category = category_filter.get()
    sort_order = sort_filter.get()
    order_by = "ASC" if sort_order == "Сначала дешевле" else "DESC"

    cursor.execute(f"""
        SELECT pr.product_name, sh.shop_name, prc.price, img.image_path, pr.category
        FROM prices prc
        JOIN products pr ON prc.product_id = pr.product_id
        JOIN images img ON prc.image_id = img.image_id
        JOIN shops sh ON img.shop_id = sh.shop_id
        WHERE pr.category=?
        ORDER BY prc.price {order_by}
    """, (selected_category,))

    for row in cursor.fetchall():
        tree.insert("", END, values=row)


# --- Окно добавления товара ---
def open_add_window():
    global add_win, shop_list_add, category_list_add, product_entry, price_entry, image_path_var
    add_win = Toplevel(root)
    add_win.title("Добавить товар")
    add_win.geometry("500x300")
    add_win.minsize(400, 250)

    # Магазин
    Label(add_win, text="Магазин").grid(row=0, column=0, padx=5, pady=5)
    shop_list_add = ttk.Combobox(add_win, state="readonly")
    shop_list_add.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    load_shops(shop_list_add)
    Button(add_win, text="Добавить магазин", command=add_shop).grid(row=0, column=2, padx=5, pady=5)

    # Категория
    Label(add_win, text="Категория").grid(row=1, column=0, padx=5, pady=5)
    category_list_add = ttk.Combobox(add_win, state="readonly")
    category_list_add.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
    load_categories(category_list_add)
    Button(add_win, text="Добавить категорию", command=add_category).grid(row=1, column=2, padx=5, pady=5)

    # Название товара
    Label(add_win, text="Название товара").grid(row=2, column=0, padx=5, pady=5)
    product_entry = Entry(add_win)
    product_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

    # Цена
    Label(add_win, text="Цена (₽)").grid(row=3, column=0, padx=5, pady=5)
    price_entry = Entry(add_win)
    price_entry.grid(row=3, column=1, padx=5, pady=5, sticky="ew")

    def validate_price(new_value):
        if new_value == "":
            return True
        try:
            float(new_value)
            return True
        except ValueError:
            return False

    vcmd = add_win.register(validate_price)
    price_entry.config(validate="key", validatecommand=(vcmd, "%P"))

    # Изображение
    Label(add_win, text="Изображение").grid(row=4, column=0, padx=5, pady=5)
    image_path_var = StringVar()
    Button(add_win, text="Выбрать изображение", command=select_image).grid(row=4, column=1, padx=5, pady=5, sticky="ew")

    # Кнопка добавить
    Button(add_win, text="Добавить товар", command=add_product).grid(row=5, column=1, padx=5, pady=10)

    for i in range(3):
        add_win.columnconfigure(i, weight=1)


# --- Интерфейс главного окна ---
Label(root, text="Категория:").grid(row=0, column=0, padx=5, pady=5, sticky=W)
category_filter = ttk.Combobox(root, state="readonly")
category_filter.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
load_categories(category_filter)
category_filter.bind("<<ComboboxSelected>>", show_products)

Label(root, text="Сортировка по цене:").grid(row=0, column=2, padx=5, pady=5, sticky=W)
sort_filter = ttk.Combobox(root, state="readonly", values=["Сначала дешевле", "Сначала дороже"])
sort_filter.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
sort_filter.current(0)
sort_filter.bind("<<ComboboxSelected>>", show_products)

Button(root, text="Добавить товар", command=open_add_window).grid(row=0, column=4, padx=5, pady=5)

# Таблица для отображения товаров
tree = ttk.Treeview(root, columns=("Название", "Магазин", "Цена", "Изображение", "Категория"), show="headings")
tree.heading("Название", text="Название")
tree.heading("Магазин", text="Магазин")
tree.heading("Цена", text="Цена (₽)")
tree.heading("Изображение", text="Изображение")
tree.heading("Категория", text="Категория")
tree.grid(row=1, column=0, columnspan=5, padx=5, pady=5, sticky="nsew")

# Масштабируемые строки и столбцы Treeview
tree_frame = tree
tree_frame.grid(row=1, column=0, columnspan=5, sticky="nsew")
root.rowconfigure(1, weight=1)

show_products()
root.mainloop()
