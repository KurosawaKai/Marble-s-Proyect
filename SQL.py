import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "mansion.db"

def create_connection():
    """Create a database connection to the SQLite database specified by DB_NAME."""
    conn = None
    try:
        conn = sqlite3.connect(DB_NAME)
    except Exception as e:
        print(f"Error connecting to database: {e}")
    return conn

def reset_database():
    """Drops all tables and re-initializes them with seed data."""
    conn = create_connection()
    if conn is None: return
    
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS sales")
    c.execute("DROP TABLE IF EXISTS leads")
    c.execute("DROP TABLE IF EXISTS products")
    conn.commit()
    conn.close()
    
    print("Base de datos reseteada. Reconstruyendo...")
    create_tables()
    seed_data()

def create_tables():
    """Create tables in the SQLite database."""
    conn = create_connection()
    if conn is None:
        return
    
    cursor = conn.cursor()
    
    # Products Table (Catalog)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            finish TEXT,
            price_m2 REAL,
            stock_m2 REAL,
            image_url TEXT
        )
    ''')

    # Leads Table (RevOps - CRM)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            interest TEXT,
            status TEXT DEFAULT 'New',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sales Table (Metrics)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity_m2 REAL,
            amount REAL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Base de datos y tablas estructuradas correctamente.")

def seed_data():
    """Seed the database with initial mock data."""
    conn = create_connection()
    if conn is None:
        return
        
    cursor = conn.cursor()
    
    # Check if products exist to avoid duplicate seeding
    cursor.execute("SELECT count(*) FROM products")
    if cursor.fetchone()[0] > 0:
        conn.close()
        print("La base de datos ya contiene información. Se omite el seeding.")
        return

    # Mock Products
    products = [
        ('Mármol Carrara', 'Mármol', 'Pulido', 85.00, 200.0, 'https://placehold.co/600x400/EEE/31343C?text=Carrara'),
        ('Granito Negro Absoluto', 'Granito', 'Mate', 110.00, 200.0, 'https://placehold.co/600x400/222/FFF?text=Granito+Negro'),
        ('Travertino Romano', 'Travertino', 'Rustico', 65.50, 200.0, 'https://placehold.co/600x400/D2B48C/FFF?text=Travertino'),
        ('Onix Miel', 'Onix', 'Retroiluminado', 250.00, 200.0, 'https://placehold.co/600x400/FFD700/000?text=Onix'),
        ('Mármol Marquina', 'Mármol', 'Pulido', 95.00, 200.0, 'https://placehold.co/600x400/000/FFF?text=Marquina'),
        ('Cuarcita Taj Mahal', 'Cuarcita', 'Pulido', 180.00, 200.0, 'https://placehold.co/600x400/F5F5DC/333?text=Taj+Mahal')
    ]
    
    cursor.executemany('''
        INSERT INTO products (name, category, finish, price_m2, stock_m2, image_url)
        VALUES (?,?,?,?,?,?)
    ''', products)
    
    # Mock Leads (Historical)
    leads = [
        ('Juan Perez', 'juan@example.com', '555-0101', 'Mármol Carrara', 'New', datetime.now() - timedelta(days=2)),
        ('Maria Salgado', 'maria@test.com', '555-0102', 'Travertino', 'Contacted', datetime.now() - timedelta(days=5)),
        ('Arq. Roberto', 'roberto@studio.com', '555-0103', 'Onix Miel', 'Closed', datetime.now() - timedelta(days=10)),
        ('Constructora Norte', 'contacto@cnorte.mx', '555-0999', 'Granito Negro Absoluto', 'New', datetime.now() - timedelta(hours=4))
    ]
    
    cursor.executemany('''
        INSERT INTO leads (name, email, phone, interest, status, created_at)
        VALUES (?,?,?,?,?,?)
    ''', leads)

    conn.commit()
    conn.close()
    print("Datos semilla (Mock Data) insertados.")

if __name__ == "__main__":
    create_tables()
    seed_data()
