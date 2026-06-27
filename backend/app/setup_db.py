import sys
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def try_connect(user, password, host, port, dbname):
    try:
        conn = psycopg2.connect(
            user=user,
            password=password,
            host=host,
            port=port,
            dbname=dbname,
            connect_timeout=3
        )
        return conn
    except Exception:
        return None

def main():
    host = "localhost"
    port = 5432
    
    # Common local dev superuser passwords to try
    postgres_passwords = ["", "postgres", "admin", "root", "intellihr_secure_pass_2026"]
    
    print("Connecting to PostgreSQL superuser interface on localhost:5432...")
    super_conn = None
    for pwd in postgres_passwords:
        super_conn = try_connect("postgres", pwd, host, port, "postgres")
        if super_conn:
            print(f"Connected successfully as 'postgres' using password: '{pwd}'")
            break
            
    if not super_conn:
        print("\n[ERROR] Could not connect to PostgreSQL as 'postgres' superuser using default passwords.")
        print("Please ensure PostgreSQL is running and you have created a database named 'intellihr_db' manually,")
        print("or updated the .env file with your local database superuser credentials.")
        sys.exit(1)
        
    super_conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = super_conn.cursor()
    
    # 1. Create intellihr_db if not exists
    try:
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'intellihr_db';")
        exists = cursor.fetchone()
        if not exists:
            print("Database 'intellihr_db' does not exist. Creating...")
            cursor.execute("CREATE DATABASE intellihr_db;")
            print("Database 'intellihr_db' created successfully.")
        else:
            print("Database 'intellihr_db' already exists.")
    except Exception as e:
        print(f"Error creating database: {e}")
        
    # 2. Create user intellihr_admin if not exists
    try:
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'intellihr_admin';")
        exists = cursor.fetchone()
        if not exists:
            print("User 'intellihr_admin' does not exist. Creating...")
            cursor.execute("CREATE USER intellihr_admin WITH PASSWORD 'intellihr_secure_pass_2026';")
            print("User 'intellihr_admin' created successfully.")
        else:
            print("User 'intellihr_admin' already exists.")
    except Exception as e:
        print(f"Error creating user: {e}")
        
    # 3. Grant privileges and assign owner
    try:
        print("Granting all privileges on database 'intellihr_db' to 'intellihr_admin'...")
        cursor.execute("ALTER DATABASE intellihr_db OWNER TO intellihr_admin;")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE intellihr_db TO intellihr_admin;")
        print("Privileges updated successfully.")
    except Exception as e:
        print(f"Error granting privileges: {e}")
        
    cursor.close()
    super_conn.close()
    print("\nDatabase initialization complete! You can now run the FastAPI backend server.")

if __name__ == "__main__":
    main()
