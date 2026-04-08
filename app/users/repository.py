from app.db import get_connection

def create_table_users():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS api_users (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    city TEXT NOT NULL
                );
            """)
        conn.commit()

def fetch_users(conn, email=None, city=None, name=None):
    query = """
        SELECT id, name, email, city
        FROM api_users
        WHERE 1=1
    """
    params = []

    if email:
        query += " AND email = %s"
        params.append(email)

    if city:
        query += " AND city = %s"
        params.append(city)

    if name:
        query += " AND name = %s"
        params.append(name)

    query += " ORDER BY id"

    with conn.cursor() as cur:
        cur.execute(query, params)
        rows = cur.fetchall()

    return rows

def fetch_user_by_id(conn, user_id: int):
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, name, email, city
            FROM api_users
            WHERE id = %s;
            """,
            (user_id,),
        )
        row = cur.fetchone()

    if row is None:
        return None
    return row

def upsert_user_db(conn, name, email, city):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO api_users (name, email, city)
            VALUES (%s, %s, %s)
            ON CONFLICT (email)
            DO UPDATE SET
                name = EXCLUDED.name,
                city = EXCLUDED.city
            RETURNING id, name, email, city;
            """,
            (name, email, city),
        )
        row = cur.fetchone()
    conn.commit()
    
    return row

def update_user_db(conn, user_id: int, name=None, city=None): 
    query = "UPDATE api_users SET"
    updates = []
    params = []

    if name is not None:
        updates.append(" name = %s")
        params.append(name)

    if city is not None:
        updates.append(" city = %s")
        params.append(city)

    if not updates:
        return None

    query += ",".join(updates)
    query += " WHERE id = %s RETURNING id, name, email, city;"
    params.append(user_id)

    with conn.cursor() as cur:
        cur.execute(query, params)
        row = cur.fetchone()

    if row is None:
        conn.rollback()
        return None

    conn.commit()
    
    return row

def delete_user(conn, user_id: int):
    with conn.cursor() as cur:
        cur.execute(
            """
            DELETE FROM api_users
            WHERE id = %s
            RETURNING id;
            """,
            (user_id,),
        )
        row = cur.fetchone()
    conn.commit()

    if row is None:
        return None
    
    return row