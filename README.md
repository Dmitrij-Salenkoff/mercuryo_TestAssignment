# MTA — Mercuryo Test Assignment

A Python CLI tool for ingesting versioned data from an API into PostgreSQL with memory-efficient pagination.

## Task Description

We have an API that returns data in the following format:

```json
{
  "items": [
    {"id": 101, "value": "Alpha", "version": 1},
    {"id": 102, "value": "Beta_old", "version": 5},
    {"id": 101, "value": "Alpha_new", "version": 2},
    {"id": 103, "value": "Gamma", "version": 1},
    {"id": 102, "value": "Beta_new", "version": 6}
  ]
}
```

**Item fields:**
- `id` (int): Unique record identifier
- `value` (str): String value
- `version` (int): Record version number

**API query parameters:** `limit`, `offset`, `date`

**Requirements:**
- Fetch data for a specified date and write to PostgreSQL
- Maintain both current values table and full history table
- Optimize for Python memory usage (PostgreSQL is powerful enough)

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker & Docker Compose

### Installation

```bash
# Clone repo
# and then install dependencies:
uv sync --frozen
```

### Running

```bash
# Start PostgreSQL and mock api
docker compose up -d

# Initialize database tables
uv run mta init-db

# Ingest data for a specific date
uv run mta ingest --date 2025-11-26
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `mta mock` | Start mock API server |
| `mta init-db` | Initialize PostgreSQL tables |
| `mta ingest --date YYYY-MM-DD` | Fetch and ingest data for a date |

## Configuration

Settings are loaded from environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `API_URL` | `http://localhost:8000` | API base URL |
| `API_LIMIT` | `100` | Page size for API requests |
| `DB_DSN` | `postgresql://postgres:postgres@localhost:5432/postgres` | PostgreSQL connection string |

## Memory Optimization

The ingestion process uses a **generator-based approach** to minimize memory usage:

1. Data is fetched page-by-page using `yield`
2. Each page is immediately written to PostgreSQL
3. Committed after each page, then released from memory
4. Only one page (~100 records) is held in memory at any time

This allows processing datasets of any size without memory issues.
