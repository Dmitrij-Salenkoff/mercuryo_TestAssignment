from collections.abc import Iterator
from typing import Any

import httpx
import psycopg

from mta.db import get_connection


def fetch_pages(
    api_url: str,
    date: str,
    limit: int = 100,
) -> Iterator[list[dict[str, Any]]]:
    offset = 0

    with httpx.Client(timeout=30.0) as client:
        while True:
            response = client.get(
                f"{api_url}/data",
                params={"limit": limit, "offset": offset, "date": date},
            )
            response.raise_for_status()
            data = response.json()

            items = data.get("items", [])
            if not items:
                break

            yield items

            if not data.get("has_more", False):
                break

            offset += limit


def upsert_batch(
    cur: psycopg.Cursor,
    items: list[dict[str, Any]],
    source_date: str,
) -> tuple[int, int]:
    """
    Returns:
        (history_count, current_count) - number of inserted/updated records
    """
    if not items:
        return 0, 0

    history_sql = """
        INSERT INTO items_history (item_id, value, version, source_date)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (item_id, version) DO NOTHING
    """

    history_data = [
        (item["id"], item["value"], item["version"], source_date) for item in items
    ]
    cur.executemany(history_sql, history_data)
    history_count = cur.rowcount

    current_sql = """
        INSERT INTO items_current (item_id, value, version, updated_at)
        VALUES (%s, %s, %s, NOW())
        ON CONFLICT (item_id) DO UPDATE SET
            value = EXCLUDED.value,
            version = EXCLUDED.version,
            updated_at = NOW()
        WHERE EXCLUDED.version > items_current.version
    """

    current_data = [(item["id"], item["value"], item["version"]) for item in items]
    cur.executemany(current_sql, current_data)
    current_count = cur.rowcount

    return history_count, current_count


def run_ingest(
    api_url: str,
    db_dsn: str,
    date: str,
    limit: int = 100,
) -> None:
    total_history = 0
    total_current = 0
    page_num = 0

    with get_connection(db_dsn) as conn:
        with conn.cursor() as cur:
            for items in fetch_pages(api_url, date, limit):
                page_num += 1
                history_count, current_count = upsert_batch(cur, items, date)
                total_history += history_count
                total_current += current_count

                conn.commit()

                print(f"Page {page_num}: ingested {len(items)} records")

    print(f"Total: {total_history} records in history, {total_current} updates current")


if __name__ == "__main__":
    from mta.config import get_settings
    import sys

    settings = get_settings()
    date: str = sys.argv[1]

    run_ingest(settings.api_url, settings.db_dsn, date)
