import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL"))


def create_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name TEXT,
                email TEXT,
                city TEXT
            );
        """)
    conn.commit()


def insert_user(conn, name, email, city):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO users (name, email, city) VALUES (%s, %s, %s);",
            (name, email, city)
        )
    conn.commit()


def get_users(conn, city):
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM users WHERE city=%s", (city,))
        return cur.fetchall()


def main():
    conn = get_connection()

    create_table(conn)

    insert_user(conn, "Alice", "alice@test.com", "Madrid")
    insert_user(conn, "Bob", "bob@test.com", "Paris")

    users = get_users(conn, "Madrid")

    print("Users from DB:")
    for user in users:
        print(user)

    conn.close()


if __name__ == "__main__":
    main()