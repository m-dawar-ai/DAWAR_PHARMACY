import sqlite3


class Database:

    def __init__(self, db_name="pharmacy.db"):
        self.db_name = db_name
        self.create_tables()

    def create_tables(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS medicines (
                    medicine_id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL,
                    expiry_date TEXT
                )
            """)

            # Safely upgrade an existing database without deleting medicines.
            columns = {
                row[1] for row in
                conn.execute("PRAGMA table_info(medicines)").fetchall()
            }
            if "expiry_date" not in columns:
                conn.execute(
                    "ALTER TABLE medicines ADD COLUMN expiry_date TEXT"
                )

            conn.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    total REAL NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sale_id INTEGER,
                    name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    subtotal REAL NOT NULL,
                    FOREIGN KEY (sale_id) REFERENCES sales(sale_id)
                )
            """)

    def save_medicine(self, medicine):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                INSERT INTO medicines
                (medicine_id, name, price, quantity, expiry_date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                medicine.medicine_id,
                medicine.name,
                medicine.price,
                medicine.quantity,
                medicine.expiry_date
            ))

    def load_medicines(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT medicine_id, name, price, quantity, expiry_date
                FROM medicines
                ORDER BY medicine_id
            """).fetchall()
            return [dict(row) for row in rows]

    def update_stock(self, medicine):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                UPDATE medicines
                SET quantity = ?
                WHERE medicine_id = ?
            """, (medicine.quantity, medicine.medicine_id))

    def update_expiry_date(self, medicine_id, expiry_date):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                UPDATE medicines
                SET expiry_date = ?
                WHERE medicine_id = ?
            """, (expiry_date, medicine_id))

    def delete_medicine(self, medicine_id):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute(
                "DELETE FROM medicines WHERE medicine_id = ?",
                (medicine_id,)
            )

    def complete_sale(self, bill_data, medicines):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.execute("""
                INSERT INTO sales (customer, phone, total)
                VALUES (?, ?, ?)
            """, (
                bill_data["customer"],
                bill_data["phone"],
                bill_data["total"]
            ))
            sale_id = cursor.lastrowid

            for item in bill_data["items"]:
                conn.execute("""
                    INSERT INTO sale_items
                    (sale_id, name, quantity, subtotal)
                    VALUES (?, ?, ?, ?)
                """, (
                    sale_id,
                    item["name"],
                    item["quantity"],
                    item["subtotal"]
                ))

            for medicine in medicines:
                conn.execute("""
                    UPDATE medicines
                    SET quantity = ?
                    WHERE medicine_id = ?
                """, (medicine.quantity, medicine.medicine_id))

    def load_sales(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            sales_rows = conn.execute(
                "SELECT * FROM sales ORDER BY sale_id"
            ).fetchall()
            sales = []

            for sale in sales_rows:
                items_rows = conn.execute("""
                    SELECT name, quantity, subtotal
                    FROM sale_items
                    WHERE sale_id = ?
                """, (sale["sale_id"],)).fetchall()

                sales.append({
                    "sale_id": sale["sale_id"],
                    "customer": sale["customer"],
                    "phone": sale["phone"],
                    "total": sale["total"],
                    "items": [dict(item) for item in items_rows]
                })
            return sales

    def load_sale_by_id(self, sale_id):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            sale = conn.execute("""
                SELECT * FROM sales
                WHERE sale_id = ?
            """, (sale_id,)).fetchone()

            if sale is None:
                return None

            items = conn.execute("""
                SELECT name, quantity, subtotal
                FROM sale_items
                WHERE sale_id = ?
            """, (sale_id,)).fetchall()

            return {
                "sale_id": sale["sale_id"],
                "customer": sale["customer"],
                "phone": sale["phone"],
                "items": [dict(item) for item in items],
                "total": sale["total"]
            }
