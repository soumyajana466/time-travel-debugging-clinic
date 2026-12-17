import os
from contextlib import asynccontextmanager
from langgraph.checkpoint.postgres import PostgresSaver

def normalize_database_url(url: str) -> str:
    return "postgresql://" + url[len("postgres://"):] if url.startswith("postgres://") else url

@asynccontextmanager
async def postgres_checkpointer():
    from psycopg_pool import ConnectionPool
    url = normalize_database_url(os.getenv(
        "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/loan_debugger"
    ))
    pool = ConnectionPool(conninfo=url, min_size=1, max_size=5,
                          kwargs={"autocommit": True}, open=False)
    pool.open()
    try:
        saver = PostgresSaver(pool)
        saver.setup()
        yield saver
    finally:
        pool.close()
