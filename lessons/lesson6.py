import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL"))


def drop_tables(conn):
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS projects;")
        cur.execute("DROP TABLE IF EXISTS users;")
    conn.commit()


def create_tables(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE users (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                city TEXT
            );
        """)

        cur.execute("""
            CREATE TABLE projects (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                status TEXT NOT NULL,
                user_id INTEGER NOT NULL REFERENCES users(id)
            );
        """)
    conn.commit()

def get_user_by_email(conn, email):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT 
                u.id
            FROM users u
            WHERE u.email = %s
            """,
            (email,)
        )
        row = cur.fetchone()

        if row is None:
            return None

        return row[0]

def insert_user(conn, name, email, city):
    try:
        with conn.cursor() as cur:
            if user_id := get_user_by_email(conn, email):
                return user_id
            cur.execute(
                """
                INSERT INTO users (name, email, city)
                VALUES (%s, %s, %s)
                ON CONFLICT (email)
                DO UPDATE SET
                    name = EXCLUDED.name,
                    city = EXCLUDED.city
                RETURNING id;
                """,
                (name, email, city),
            )
            user_id = cur.fetchone()[0]
        conn.commit()
        return user_id

    except psycopg.errors.UniqueViolation:
        print(f"User with email {email} already exists")
        conn.rollback()


def insert_project(conn, name, status, user_id):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO projects (name, status, user_id)
            VALUES (%s, %s, %s);
            """,
            (name, status, user_id),
        )
    conn.commit()


def get_projects_with_users(conn):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.id,
                p.name,
                p.status,
                u.name AS user_name,
                u.email
            FROM projects p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.id;
            """
        )
        return cur.fetchall()


def get_projects_by_status(conn, status):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.id,
                p.name,
                p.status,
                u.name AS user_name,
                u.email
            FROM projects p
            JOIN users u ON p.user_id = u.id
            WHERE p.status = %s
            """,
            (status,)
        )
        return cur.fetchall()

def get_projects_by_user_email(conn, email):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.id,
                p.name,
                p.status,
                u.name AS user_name,
                u.email
            FROM projects p
            JOIN users u ON p.user_id = u.id
            WHERE u.email = %s
            """,
            (email,)
        )
        return cur.fetchall()

def main():
    conn = get_connection()

    drop_tables(conn)
    create_tables(conn)

    alice_id = insert_user(conn, "Alice", "alice@test.com", "Madrid")
    alice_id = insert_user(conn, "Alice", "alice@test.com", "Madrid")
    bob_id = insert_user(conn, "Bob", "bob@test.com", "Paris")

    insert_project(conn, "CRM Implementation", "active", alice_id)
    insert_project(conn, "Data Cleanup", "planned", alice_id)
    insert_project(conn, "API Refactor", "active", bob_id)

    rows = get_projects_with_users(conn)

    print("Projects with users:")
    for row in rows:
        print(row)


    rows = get_projects_by_status(conn, "active")
    print("Projects by active status:")
    for row in rows:
        print(row)

    rows = get_projects_by_user_email(conn, "alice@test.com")
    print("Projects by user email:")
    for row in rows:
        print(row)

    conn.close()


if __name__ == "__main__":
    main()