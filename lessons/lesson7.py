import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(os.getenv("DATABASE_URL"))


def create_user_and_project(conn, name, email, city, project_name):
    try:
        with conn.cursor() as cur:

            # user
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

            # project
            cur.execute(
                """
                INSERT INTO projects (name, status, user_nonsense)
                VALUES (%s, %s, %s);
                """,
                (project_name, "active", user_id),
            )

        conn.commit()
        print("SUCCESS: user + project created")

    except Exception as e:
        conn.rollback()
        print("ERROR:", e)


def main():
    conn = get_connection()

    create_user_and_project(
        conn,
        "Charlie",
        "charlie@test.com",
        "Berlin",
        "New Platform 2"
    )

    conn.close()


if __name__ == "__main__":
    main()