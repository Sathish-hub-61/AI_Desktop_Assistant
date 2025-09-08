import sqlite3

def create_tables():
    conn = sqlite3.connect("database/assistant.db")
    cursor = conn.cursor()

    # History table
    cursor.execute('''CREATE TABLE IF NOT EXISTS history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        user_query TEXT,
                        assistant_response TEXT
                    )''')

    # Tasks table
    cursor.execute('''CREATE TABLE IF NOT EXISTS tasks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        task_name TEXT,
                        due_time TEXT,
                        status TEXT DEFAULT 'pending'
                    )''')

    # Files table
    cursor.execute('''CREATE TABLE IF NOT EXISTS files (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        action TEXT,
                        file_path TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )''')

    # Emails table
    cursor.execute('''CREATE TABLE IF NOT EXISTS emails (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        recipient TEXT,
                        subject TEXT,
                        body TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )''')

    conn.commit()
    conn.close()
    print("✅ Database setup completed!")

if __name__ == "__main__":
    create_tables()
