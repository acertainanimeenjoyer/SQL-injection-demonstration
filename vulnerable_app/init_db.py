import sqlite3
import os

DB_FILE = 'database.db'

def init_database():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"[+] Removed existing {DB_FILE}")
    
    # Create new database connection
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    print(f"[+] Created new {DB_FILE}")
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    print("[+] Created 'users' table")
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')
    print("[+] Created 'products' table")
    
    fake_users = [
        ('admin', 'admin123', 'admin'),
        ('alice', 'alice456', 'user'),
        ('bob', 'bob789', 'user')
    ]
    
    cursor.executemany(
        'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
        fake_users
    )
    print(f"[+] Inserted {len(fake_users)} fake users")
    
    fake_products = [
        ('Laptop', 999.99),
        ('Mouse', 29.99),
        ('Keyboard', 79.99),
        ('Monitor', 299.99),
        ('USB Cable', 9.99)
    ]
    
    cursor.executemany(
        'INSERT INTO products (name, price) VALUES (?, ?)',
        fake_products
    )
    print(f"[+] Inserted {len(fake_products)} fake products")
    
    conn.commit()
    
    print("\n[+] Verification:")
    
    cursor.execute('SELECT COUNT(*) FROM users')
    user_count = cursor.fetchone()[0]
    print(f"    Users in database: {user_count}")
    
    cursor.execute('SELECT COUNT(*) FROM products')
    product_count = cursor.fetchone()[0]
    print(f"    Products in database: {product_count}")
    
    # Display sample data
    print("\n[+] Sample Users:")
    cursor.execute('SELECT id, username, role FROM users')
    for row in cursor.fetchall():
        print(f"    ID: {row[0]}, Username: {row[1]}, Role: {row[2]}")
    
    print("\n[+] Sample Products:")
    cursor.execute('SELECT id, name, price FROM products')
    for row in cursor.fetchall():
        print(f"    ID: {row[0]}, Name: {row[1]}, Price: ${row[2]}")
    
    conn.close()
    print(f"\n[+] Database initialization complete!")
    print(f"[+] Database file: {os.path.abspath(DB_FILE)}")

if __name__ == '__main__':
    print("SQL Injection Demo - Database Initialization (Vulnerable App)")
    init_database()
    print("\nNext step: Run 'python app.py' to start the vulnerable app")
