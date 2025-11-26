import psycopg

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS items_history (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL,
    value TEXT NOT NULL,
    version INTEGER NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source_date DATE NOT NULL,
    UNIQUE (item_id, version)
);

CREATE TABLE IF NOT EXISTS items_current (
    item_id INTEGER PRIMARY KEY,
    value TEXT NOT NULL,
    version INTEGER NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
"""


def init_database(db_dsn: str) -> None:
    with psycopg.connect(db_dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLES_SQL)
        conn.commit()


def get_connection(db_dsn: str) -> psycopg.Connection:
    return psycopg.connect(db_dsn)
