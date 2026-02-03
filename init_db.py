import sqlite3
import os

def init_db():
    # Remove existing db to start fresh if needed, or just connect
    if os.path.exists("library.db"):
        os.remove("library.db")
        
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    
    # Create Tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            joined_date TEXT DEFAULT CURRENT_DATE
        )
    """)
    
    # Seed Data
    books = [
        ("1984", "George Orwell", "Available"),
        ("The Hobbit", "J.R.R. Tolkien", "Checked Out"),
        ("The Great Gatsby", "F. Scott Fitzgerald", "Available"),
        ("Pride and Prejudice", "Jane Austen", "Available"),
        ("Harry Potter and the Sorcerer's Stone", "J.K. Rowling", "Available")
    ]
    
    members = [
        ("John Smith", "2023-01-15"),
        ("Alice Wonderland", "2023-06-20"),
        ("Bob Builder", "2023-11-05")
    ]
    
    cursor.executemany("INSERT INTO books (title, author, status) VALUES (?,?,?)", books)
    cursor.executemany("INSERT INTO members (name, joined_date) VALUES (?,?)", members)
    
    conn.commit()
    conn.close()
    print("Library Database Initialized and Seeded.")

if __name__ == "__main__":
    init_db()
