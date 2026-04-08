import os

from psycopg_pool import ConnectionPool
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

pool = ConnectionPool(conninfo=DATABASE_URL)


def get_connection():
    return pool.connection()

def get_db():
    with pool.connection() as conn:
        yield conn