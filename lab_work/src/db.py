
import sqlite3

DB_PATH = "shop.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'customer',
            discount REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER DEFAULT 0,
            category TEXT
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total REAL,
            address TEXT,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    """)
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products = [
            ("Ноутбук HP Pavilion", 25999.99, 10, "electronics"),
            ("Смартфон Samsung A54", 12499.00, 25, "electronics"),
            ("Навушники Sony WH-1000XM5", 8799.50, 15, "electronics"),
            ("Клавіатура Logitech MX Keys", 3299.00, 30, "peripherals"),
            ("Мишка Logitech MX Master 3", 2499.00, 40, "peripherals"),
        ]
        cursor.executemany(
            "INSERT INTO products (name, price, stock, category) VALUES (?, ?, ?, ?)",
            products
        )
    conn.commit()
    conn.close()

def searchProducts(query, min_price=None, max_price=None, category=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    sql = f"SELECT * FROM products WHERE name LIKE '%{query}%'"
    if min_price is not None:
        sql += f" AND price >= {min_price}"
    if max_price is not None:
        sql += f" AND price <= {max_price}"
    if category:
        sql += f" AND category = '{category}'"
    cursor.execute(sql)
    results = cursor.fetchall()
    conn.close()
    return results

def getProductById(product_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    conn.close()
    return product
