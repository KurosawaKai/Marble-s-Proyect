import sqlite3
import SQL
from datetime import datetime

DB_NAME = "mansion.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def add_lead(name, email, phone, interest):
    """Creates a new lead in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO leads (name, email, phone, interest, status)
            VALUES (?, ?, ?, ?, 'New')
        ''', (name, email, phone, interest))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding lead: {e}")
        return False
    finally:
        conn.close()

def update_inventory(product_id, new_stock):
    """Updates the stock level for a specific product."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('UPDATE products SET stock_m2 = ? WHERE id = ?', (new_stock, product_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating inventory: {e}")
        return False
    finally:
        conn.close()

def register_sale(lead_id, product_name, quantity_sold):
    """Converts a lead to 'Closed-Won' and updates inventory."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 1. Update Lead Status
        cursor.execute("UPDATE leads SET status = 'Closed-Won' WHERE id = ?", (lead_id,))
        
        # 2. Update Inventory (Lookup product by name first - simplified logic)
        cursor.execute("SELECT id, stock_m2 FROM products WHERE name = ?", (product_name,))
        row = cursor.fetchone()
        
        if row:
            prod_id, current_stock = row
            new_stock = current_stock - quantity_sold
            cursor.execute("UPDATE products SET stock_m2 = ? WHERE id = ?", (new_stock, prod_id))
            
            # 3. Record Sale (optional if sales table exists)
            cursor.execute("INSERT INTO sales (product_id, quantity_m2, amount) VALUES (?, ?, ?)", 
                           (prod_id, quantity_sold, 0.0)) # Amount 0.0 placeholder
            
        conn.commit()
        return True, "Venta registrada y stock actualizado."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def hard_reset():
    """Wipes the database and restores initial state."""
    try:
        SQL.reset_database()
        return True, "Sistema reiniciado de fábrica."
    except Exception as e:
        return False, str(e)

