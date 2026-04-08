from app.users.repository import fetch_users, create_table_users, fetch_user_by_id, upsert_user_db, update_user_db, delete_user

def create_users_table():
    create_table_users()

def get_users(conn, email=None, city=None, name=None):
    rows = fetch_users(conn, email=email, city=city, name=name)

    return [
        {
            "id": r[0],
            "name": r[1],
            "email": r[2],
            "city": r[3],
        }
        for r in rows
    ]

def get_user_by_id(conn, user_id: int):
    row = fetch_user_by_id(conn, user_id)

    return {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "city": row[3],
    }

def upsert_user(conn, name, email, city):
    normalized_name, normalized_email, normalized_city = normalize_user_data(
        name, email, city
    )

    row = upsert_user_db(
        conn,
        normalized_name,
        normalized_email,
        normalized_city,
    )

    return {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "city": row[3],
    }

def update_user_by_id(conn, user_id: int, name=None, city=None):
    normalized_name, normalized_city = normalize_user_update(name, city)
    row = update_user_db(conn, user_id, normalized_name, normalized_city)
    
    return {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "city": row[3],
    } 

def delete_user_by_id(conn, user_id: int):
    row = delete_user(conn, user_id)
    return {
        "id": row[0]
    }

def normalize_user_data(name: str, email: str, city: str):
    normalized_name = name.strip()
    normalized_email = email.strip().lower()
    normalized_city = city.strip()

    if len(normalized_name) < 2:
        raise ValueError("Name must be at least 2 characters long")

    if len(normalized_city) < 2:
        raise ValueError("City must be at least 2 characters long")

    return normalized_name, normalized_email, normalized_city

def normalize_user_update(name=None, city=None):
    normalized_name = None
    normalized_city = None

    if name is not None:
        normalized_name = name.strip()
        if len(normalized_name) < 2:
            raise ValueError("Name must be at least 2 characters long")

    if city is not None:
        normalized_city = city.strip()
        if len(normalized_city) < 2:
            raise ValueError("City must be at least 2 characters long")

    return normalized_name, normalized_city