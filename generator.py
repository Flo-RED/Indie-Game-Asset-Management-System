import sqlite3
import random
from datetime import datetime, timedelta
from faker import Faker


def populate_data():
    fake = Faker()
    conn = sqlite3.connect("game_dev.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # Generate 15 Developers
    dev_ids = []
    for _ in range(15):
        name = fake.name()
        cursor.execute("INSERT INTO Developer (name) VALUES (?)", (name,))
        dev_ids.append(cursor.lastrowid)

    # Generate 5 Projects
    proj_ids = []
    game_titles = ["Neon Samurai", "Ghost Woods", "Mars Colony", "Card Quest", "Aqua Racer"]
    for title in game_titles:
        days_ago = random.randint(0, 45)
        fake_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute("INSERT INTO Project (title, last_updated) VALUES (?, ?)", (title, fake_date))
        proj_ids.append(cursor.lastrowid)

    # Assign Developers to Projects (Members)
    roles = ["Lead Programmer", "Junior Artist", "Sound Designer", "Project Manager"]
    for p_id in proj_ids:
        # Each project gets 2 to 4 random developers
        assigned_devs = random.sample(dev_ids, k=random.randint(2, 4))
        for d_id in assigned_devs:
            role = random.choice(roles)
            cursor.execute("INSERT OR IGNORE INTO Member (project_id, dev_id, role) VALUES (?, ?, ?)", 
                           (p_id, d_id, role))

    # Generate 40 random Assets
    asset_types = ["Code", "3D Model", "Texture", "Audio", "UI Script"]
    for _ in range(40):
        asset_name = f"{fake.word().capitalize()}_{random.randint(10, 99)}"
        a_type = random.choice(asset_types)
        size_mb = random.randint(1, 1024)
        
        # Link to a random developer and project
        p_id = random.choice(proj_ids)
        d_id = random.choice(dev_ids) 
        
        cursor.execute("INSERT INTO Asset (name, type, size_mb, dev_id, project_id) VALUES (?, ?, ?, ?, ?)",
                       (asset_name, a_type, size_mb, d_id, p_id))

    conn.commit()
    conn.close()
    print("Successfully populated database with consistent test data.")


if __name__ == "__main__":
    populate_data()