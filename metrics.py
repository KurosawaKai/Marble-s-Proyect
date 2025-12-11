import sqlite3
import pandas as pd

DB_NAME = "mansion.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def get_total_inventory_valuation():
    """Calculates total value of current stock."""
    conn = get_connection()
    df = pd.read_sql("SELECT price_m2, stock_m2 FROM products", conn)
    conn.close()
    
    if df.empty: return 0.0
    
    df['valuation'] = df['price_m2'] * df['stock_m2']
    total_val = df['valuation'].sum()
    return total_val

def get_stock_alerts(threshold=50):
    """Returns products with stock below threshold."""
    conn = get_connection()
    df = pd.read_sql(f"SELECT name, stock_m2 FROM products WHERE stock_m2 < {threshold}", conn)
    conn.close()
    return df

def get_lead_stats():
    """Returns breakdown of leads by status."""
    conn = get_connection()
    df = pd.read_sql("SELECT status, count(*) as count FROM leads GROUP BY status", conn)
    conn.close()
    return df

def get_top_interested_products():
    """Returns products with most leads associated."""
    conn = get_connection()
    df = pd.read_sql("SELECT interest, count(*) as count FROM leads GROUP BY interest ORDER BY count DESC", conn)
    conn.close()
    return df

def get_revenue_over_time():
    """Returns revenue grouped by month."""
    conn = get_connection()
    # SQLite strftime for month grouping YYYY-MM
    query = """
        SELECT strftime('%Y-%m', sale_date) as month, SUM(amount) as revenue 
        FROM sales 
        GROUP BY month 
        ORDER BY month
    """
    df = pd.read_sql(query, conn)
    conn.close()
    
    if not df.empty:
        df = df.dropna(subset=['month'])
        
    return df

def get_monthly_leads():
    """Returns lead volume grouped by month."""
    conn = get_connection()
    query = """
        SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as leads 
        FROM leads 
        GROUP BY month 
        ORDER BY month
    """
    df = pd.read_sql(query, conn)
    conn.close()
    
    if not df.empty:
        df = df.dropna(subset=['month'])
        
    return df
