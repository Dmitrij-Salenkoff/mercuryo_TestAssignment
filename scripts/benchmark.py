import argparse
import time
import tracemalloc

from mta.config import get_settings
from mta.ingest import run_ingest


def run_benchmark(date: str, limit: int = 100) -> None:
    settings = get_settings()

    print(f"API URL: {settings.api_url}")
    print(f"Date: {date}")
    print(f"Page limit: {limit}")
    print("-" * 40)

    tracemalloc.start()
    start_time = time.perf_counter()

    run_ingest(settings.api_url, settings.db_dsn, date, limit)

    duration = time.perf_counter() - start_time
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("-" * 40)
    print(f"Duration: {duration:.2f}s")
    print(f"Current memory: {current / 1024 / 1024:.2f} MB")
    print(f"Peak memory: {peak / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    run_benchmark(args.date, args.limit)
