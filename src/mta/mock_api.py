import random
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Query

app = FastAPI(title="Mock Data API")


def generate_large_dataset(date_str: str, total_records: int = 10000) -> list[dict]:
    random.seed(hash(date_str))

    items = []
    names = [
        "Alpha",
        "Beta",
        "Gamma",
        "Delta",
        "Epsilon",
        "Zeta",
        "Eta",
        "Theta",
        "Iota",
        "Kappa",
        "Lambda",
        "Mu",
        "Nu",
        "Xi",
        "Omicron",
        "Pi",
        "Rho",
        "Sigma",
        "Tau",
        "Upsilon",
        "Phi",
        "Chi",
        "Psi",
        "Omega",
    ]

    for _ in range(total_records):
        record_id = random.randint(1, total_records // 3)
        version = random.randint(1, 10)
        name = random.choice(names)
        suffix = random.choice(
            ["", "_new", "_old", "_updated", "_final", "_v2", "_obsolete"]
        )

        items.append(
            {
                "id": record_id,
                "value": f"{name}{suffix}_{record_id}",
                "version": version,
            }
        )

    return items


@app.get("/data")
async def get_data(
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    date: Optional[str] = Query(default=None),
):
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    all_items = generate_large_dataset(date, total_records=10000)

    total = len(all_items)

    paginated_items = all_items[offset : offset + limit]
    has_more = (offset + limit) < total

    return {
        "items": paginated_items,
        "total": total,
        "has_more": has_more,
        "offset": offset,
        "limit": limit,
    }


@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
