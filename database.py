import sqlite3

DB_NAME = "purchase_planner.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                sale_date TEXT NOT NULL,
                FOREIGN KEY (product_id)
                    REFERENCES products(id)
                    ON DELETE CASCADE
            )
        """)
    return conn


def add_product(name, quantity, price, min_quantity):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO products
            (name, quantity, price, min_quantity)
            VALUES (?, ?, ?, ?)
        """, (name, quantity, price, min_quantity))


def get_products():
    with get_connection() as conn:
        return conn.execute("""
            SELECT id, name, quantity, price, min_quantity
            FROM products
            ORDER BY id
        """).fetchall()


def update_product(product_id, name, quantity, price, min_quantity):
    with get_connection() as conn:
        conn.execute("""
            UPDATE products
            SET name = ?, quantity = ?,
                price = ?, min_quantity = ?
            WHERE id = ?
        """, (name, quantity, price, min_quantity, product_id))


def delete_product(product_id):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM products
            WHERE id = ?
        """, (product_id,))

def add_sale(product_id, quantity, sale_date):
    if quantity <= 0:
        raise ValueError("Количество должно быть больше нуля")

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE products
            SET quantity = quantity - ?
            WHERE id = ? AND quantity >= ?
        """, (quantity, product_id, quantity))

        if cursor.rowcount == 0:
            raise ValueError("Недостаточно товара на складе")

        conn.execute("""
            INSERT INTO sales
            (product_id, quantity, sale_date)
            VALUES (?, ?, ?)
        """, (product_id, quantity, str(sale_date)))
        
def get_sales():
    with get_connection() as conn:
        return conn.execute("""
            SELECT s.id, p.name, s.quantity, s.sale_date
            FROM sales s
            JOIN products p ON s.product_id = p.id
            ORDER BY s.sale_date DESC
        """).fetchall()


def get_total_sales(product_id):
    with get_connection() as conn:
        return conn.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM sales
            WHERE product_id = ?
            AND sale_date BETWEEN
                date('now', 'localtime', '-29 days')
                AND date('now', 'localtime')
        """, (product_id,)).fetchone()[0]