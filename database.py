import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "echoguard.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us convert rows to dicts easily
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # 1. Shipments
    cur.execute("""
        CREATE TABLE IF NOT EXISTS shipments (
            shipment_id TEXT PRIMARY KEY,
            supplier_id TEXT,
            product_id TEXT,
            quantity INTEGER,
            origin TEXT,
            destination TEXT,
            status TEXT,
            expected_date TEXT,
            current_node TEXT
        )
    """)

    # 2. Append-only Shipment Events (EchoGuard's forensic log)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS shipment_events (
            x   event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            shipment_id TEXT,
            node TEXT,
            status TEXT,
            timestamp TEXT
        )
    """)

    # 3. Inventory
    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            product_name TEXT,
            branch TEXT,
            current_stock INTEGER,
            daily_demand INTEGER,
            reorder_level INTEGER
        )
    """)

    # 4. Suppliers
    cur.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id TEXT PRIMARY KEY,
            supplier_name TEXT,
            total_orders INTEGER,
            delayed_orders INTEGER,
            avg_delay_days REAL,
            reliability_score REAL
        )
    """)

    # 5. Customer Orders
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer TEXT,
            product_id TEXT,
            branch TEXT,
            quantity INTEGER,
            delivery_date TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()