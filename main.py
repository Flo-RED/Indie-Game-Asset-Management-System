import sqlite3
from tabulate import tabulate


def get_db_connection():
    # Database path relative to your current folder
    conn = sqlite3.connect("game_dev.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def workload_oversight():
    """Q1: Which devs are on which projects and their roles?"""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT Developer.name, Project.title, Member.role
    FROM Member
    JOIN Developer ON Member.dev_id = Developer.dev_id
    JOIN Project ON Member.project_id = Project.project_id
    ORDER BY Developer.name;
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    print("\n--- WORKLOAD OVERSIGHT ---")
    print(tabulate(rows, headers=["Developer", "Project", "Role"], tablefmt="grid"))
    conn.close()


def asset_distribution():
    """Q2: Asset counts per type per project"""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT Project.title, Asset.type, COUNT(Asset.asset_id)
    FROM Asset
    JOIN Project ON Asset.project_id = Project.project_id
    GROUP BY Project.title, Asset.type;
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    print("\n--- ASSET DISTRIBUTION ---")
    print(tabulate(rows, headers=["Project", "Type", "Count"], tablefmt="grid"))
    conn.close()


def resource_tracking():
    """Q3: Total storage size per developer"""
    dev_name = input("\nEnter developer name: ")
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT Developer.name, SUM(Asset.size_mb)
    FROM Asset
    JOIN Developer ON Asset.dev_id = Developer.dev_id
    WHERE Developer.name LIKE ?
    GROUP BY Developer.dev_id;
    """
    cursor.execute(query, ("%" + dev_name + "%",))
    rows = cursor.fetchall()
    if rows:
        print("\n--- RESOURCE REPORT ---")
        print(tabulate(rows, headers=["Developer", "Total Size (MB)"], tablefmt="grid"))
    else:
        print("\nNo data found for that developer.")
    conn.close()


def project_health():
    """Q4: Identify projects with no activity in 30 days"""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    SELECT title, last_updated
    FROM Project
    WHERE last_updated < datetime(\"now\", \"-30 days\");
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    print("\n--- PROJECT HEALTH (INACTIVE > 30 DAYS) ---")
    if rows:
        print(tabulate(rows, headers=["Project Title", "Last Activity"], tablefmt="grid"))
    else:
        print("All projects are currently active!")
    conn.close()


def add_asset_test_trigger():
    """Q5: Add Asset and demonstrate the trigger"""
    print("\n--- ADDING NEW ASSET ---")
    p_name = input("Enter Project Title: ")
    d_name = input("Enter Developer Name: ")
    
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT project_id FROM Project WHERE title = ?;", (p_name,))
    p_result = cursor.fetchone()

    cursor.execute("SELECT dev_id FROM Developer WHERE name = ?;", (d_name,))
    d_result = cursor.fetchone()

    if not p_result or not d_result:
        print("Error: Project or Developer not found. Check names in 'Browse Data'.")
        conn.close()
        return

    asset_name = input("Asset Name: ")
    a_type = input("Type (Code/3D Model/Audio): ")
    try:
        size = int(input("Size in MB: "))
    except ValueError:
        print("Error: Size must be a number.")
        conn.close()
        return

    cursor.execute("""
        INSERT INTO Asset (name, type, size_mb, dev_id, project_id)
        VALUES (?, ?, ?, ?, ?);
    """, (asset_name, a_type, size, d_result[0], p_result[0]))
    
    conn.commit()
    print(f"\nSuccess! Asset '{asset_name}' added.")
    print("Trigger Note: Project 'last_updated' timestamp has been refreshed.")
    conn.close()


def manager_view_report():
    """Uses the SQL VIEW to show a high-level summary"""
    conn = get_db_connection()
    cursor = conn.cursor()
    # We query the VIEW just like a table!
    cursor.execute("SELECT * FROM ProjectSummary;")
    rows = cursor.fetchall()
    
    print("\n--- HIGH-LEVEL MANAGER REPORT (FROM SQL VIEW) ---")
    headers = ["Project Title", "Team Size", "Assets", "Storage (MB)"]
    print(tabulate(rows, headers=headers, tablefmt="grid"))
    conn.close()


def view_all_developers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT dev_id, name FROM Developer;")
    rows = cursor.fetchall()
    print("\n--- ALL DEVELOPERS ---")
    print(tabulate(rows, headers=["ID", "Name"], tablefmt="grid"))
    conn.close()


def view_all_projects():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT project_id, title, last_updated FROM Project;")
    rows = cursor.fetchall()
    print("\n--- ALL PROJECTS ---")
    print(tabulate(rows, headers=["ID", "Title", "Last Activity"], tablefmt="grid"))
    conn.close()


def view_all_assets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT asset_id, name, type, size_mb FROM Asset;")
    rows = cursor.fetchall()
    print("\n--- ALL ASSETS ---")
    print(tabulate(rows, headers=["ID", "Name", "Type", "Size (MB)"], tablefmt="grid"))
    conn.close()


def main_menu():
    while True:
        print("\n=== GAME DEV MANAGEMENT SYSTEM ===")
        print("1. Workload Oversight")
        print("2. Asset Distribution")
        print("3. Resource Tracking")
        print("4. Project Health Check")
        print("5. Add Asset")
        print("7. Manager Report")
        print("6. Browse Data")
        print("q. Exit")
        
        choice = input("\nSelect Option: ")

        if choice == "1": workload_oversight()
        elif choice == "2": asset_distribution()
        elif choice == "3": resource_tracking()
        elif choice == "4": project_health()
        elif choice == "5": add_asset_test_trigger()
        elif choice == "7": manager_view_report()
        elif choice == "6":
            print("\n--- BROWSE DATA ---")
            print("a. View All Developers")
            print("b. View All Projects")
            print("c. View All Assets")
            sub = input("Select: ")
            if sub == "a": view_all_developers()
            elif sub == "b": view_all_projects()
            elif sub == "c": view_all_assets()
        elif choice == "q": break
        else: print("Invalid Choice.")
        input("\nPress Enter to return to menu...")


if __name__ == "__main__":
    main_menu()