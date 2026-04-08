import os
import psycopg
from dotenv import load_dotenv

def connect_db():
    load_dotenv()

    conn = psycopg.connect(os.getenv("DATABASE_URL"))

    cur = conn.cursor()
    cur.execute("SELECT 1;")

    print("Connection OK:", cur.fetchone())

    cur.close()
    conn.close()

def main():
    connect_db()
    print("Hello from python-backend-learning!")


if __name__ == "__main__":
    main()
