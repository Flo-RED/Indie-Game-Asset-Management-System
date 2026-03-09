import sqlite3


def init_db():
    conn = sqlite3.connect("game_dev.db")
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON;")

    # Developer Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Developer (
            dev_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    # Project Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Project (
            project_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Member Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Member (
            project_id INTEGER,
            dev_id INTEGER,
            role TEXT NOT NULL,
            PRIMARY KEY (project_id, dev_id),
            FOREIGN KEY (project_id) REFERENCES Project(project_id) ON DELETE CASCADE,
            FOREIGN KEY (dev_id) REFERENCES Developer(dev_id) ON DELETE CASCADE
        )
    """)

    # Asset Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Asset (
            asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            size_mb INTEGER NOT NULL,
            dev_id INTEGER,
            project_id INTEGER,
            FOREIGN KEY (dev_id) REFERENCES Developer(dev_id),
            FOREIGN KEY (project_id) REFERENCES Project(project_id)
        )
    """)

    # Automatically updates the Project timestamp when a new asset is added
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS update_project_timestamp
        AFTER INSERT ON Asset
        BEGIN
            UPDATE Project 
            SET last_updated = CURRENT_TIMESTAMP 
            WHERE project_id = NEW.project_id;
        END;
    """)

    # This creates a virtual table that combines data for the Manager's Report
    cursor.execute("""
        CREATE VIEW IF NOT EXISTS ProjectSummary AS
        SELECT 
            p.title AS Project_Name,
            COUNT(DISTINCT m.dev_id) AS Team_Size,
            COUNT(a.asset_id) AS Total_Assets,
            SUM(a.size_mb) AS Total_Storage_MB
        FROM Project p
        LEFT JOIN Member m ON p.project_id = m.project_id
        LEFT JOIN Asset a ON p.project_id = a.project_id
        GROUP BY p.project_id;
    """)

    conn.commit()
    conn.close()
    print("Database and Tables created successfully based on E/R Diagram.")


if __name__ == "__main__":
    init_db()