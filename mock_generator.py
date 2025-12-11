import sqlite3
import random
from datetime import datetime, timedelta
import SQL  # Reusing seed logic connection if needed, but direct is safer

DB_NAME = "mansion.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

DEMO_NAMES = ["Arquitecto Luis", "Constructora Vertical", "Diseños Modernos", "Hotel Riviera", "Residencia Lomas", "Grupo Inmobiliario"]
DEMO_EMAILS = ["contacto@arq.com", "compras@const.mx", "info@disenos.com", "gerencia@hotel.com"]

def clean_demo_data():
    conn = get_connection()
    c = conn.cursor()
    # Optional: Clear old demo data if we had a flag, for now we just append
    # c.execute("DELETE FROM leads WHERE email LIKE '%@demo.com'") 
    conn.close()

def batch_generate_leads(n=50):
    conn = get_connection()
    c = conn.cursor()
    
    products = c.execute("SELECT name FROM products").fetchall()
    prod_names = [p[0] for p in products]
    
    print(f"Generando {n} leads históricos...")
    
    for _ in range(n):
        # Weighted status: More 'Closed', some 'New'
        status = random.choices(['New', 'Contacted', 'Proposal Sent', 'Closed-Won', 'Closed-Lost'], weights=[10, 20, 30, 25, 15])[0]
        
        # Random date in last 6 months
        days_ago = random.randint(0, 180)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        c.execute('''
            INSERT INTO leads (name, email, phone, interest, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            random.choice(DEMO_NAMES), 
            random.choice(DEMO_EMAILS), 
            f"555-{random.randint(1000,9999)}",
            random.choice(prod_names),
            status,
            created_at
        ))
        
        # If Closed-Won, maybe generate a sale?
        if status == 'Closed-Won':
            pass # We handle sales separately to control revenue charts explicitly
            
    conn.commit()
    conn.close()
    return True

def batch_generate_sales(n=30):
    conn = get_connection()
    c = conn.cursor()
    
    products = c.execute("SELECT id, price_m2 FROM products").fetchall()
    
    print(f"Generando {n} ventas históricas...")
    
    for _ in range(n):
        prod = random.choice(products)
        p_id, price = prod
        
        qty = random.randint(20, 200)
        amount = qty * price
        
        # Random date in last 6 months
        days_ago = random.randint(0, 180)
        sale_date = datetime.now() - timedelta(days=days_ago)
        
        c.execute('''
            INSERT INTO sales (product_id, quantity_m2, amount, sale_date)
            VALUES (?, ?, ?, ?)
        ''', (p_id, qty, amount, sale_date))
        
    conn.commit()
    conn.close()
    return True

if __name__ == "__main__":
    batch_generate_leads(50)
    batch_generate_sales(30)
    print("Demo Data Generation Complete.")
