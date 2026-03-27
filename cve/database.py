"""
Database module for user authentication
Using SQLite3 (built into Python)
SQLite version: 3.x (comes with Python 3.x)

This module is INTENTIONALLY VULNERABLE to SQL Injection for CTF purposes.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "krusty_krab.db")

def init_db():
    """Initialize the database with users table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    """)
    
    # Create secrets table (for extra fun)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS secrets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            secret_key TEXT NOT NULL,
            secret_value TEXT NOT NULL
        )
    """)
    
    # Insert default admin user
    try:
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "admin", "admin")
        )
    except sqlite3.IntegrityError:
        pass  # User already exists
    
    # Insert some secrets for players to find
    try:
        cursor.execute(
            "INSERT INTO secrets (secret_key, secret_value) VALUES (?, ?)",
            ("krabby_patty_formula", "The secret ingredient is... LOVE! (and maybe some path traversal)")
        )
        cursor.execute(
            "INSERT INTO secrets (secret_key, secret_value) VALUES (?, ?)",
            ("plankton_password", "chumbucket123")
        )
        cursor.execute(
            "INSERT INTO secrets (secret_key, secret_value) VALUES (?, ?)",
            ("mr_krabs_hint", "Check those tar archives carefully... symlinks are your friend!")
        )
    except sqlite3.IntegrityError:
        pass
    
    conn.commit()
    conn.close()

def authenticate_user(username, password):
    """
    VULNERABLE AUTHENTICATION FUNCTION
    This function is intentionally vulnerable to SQL injection.
    
    Example SQLi payloads:
    - Username: admin' OR '1'='1
    - Username: admin'--
    - Username: ' UNION SELECT 1,secret_key,secret_value,'admin' FROM secrets--
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # VULNERABLE QUERY - string concatenation instead of parameterized query
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'success': True,
                'username': result[1],
                'role': result[3] if len(result) > 3 else 'user'
            }
        else:
            return {'success': False}
    except sqlite3.Error as e:
        conn.close()
        # In a real app, you'd log this. For CTF, we'll return the error (gives hints!)
        return {'success': False, 'error': str(e)}

def get_all_secrets():
    """Helper function to dump all secrets (for debugging/testing)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM secrets")
    secrets = cursor.fetchall()
    conn.close()
    return secrets

def get_all_users():
    """Helper function to dump all users (for debugging/testing)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

# Initialize database on import
init_db()