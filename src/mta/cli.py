import click

from mta.config import get_settings


@click.group()
def cli() -> None:
    """MTA - Mercuryo Test Assignment CLI."""
    pass


@cli.command()
@click.option("--host", default="0.0.0.0")
@click.option("--port", default=8000, type=int)
def mock(host: str, port: int) -> None:
    import uvicorn

    from mta.mock_api import app

    uvicorn.run(
        app,
        host=host,
        port=port,
    )


@cli.command()
@click.option(
    "--date",
    required=True,
)
def ingest(date: str) -> None:
    from mta.ingest import run_ingest

    settings = get_settings()
    click.echo(f"Ingesting data for {date}")

    run_ingest(
        api_url=settings.api_url,
        db_dsn=settings.db_dsn,
        date=date,
        limit=settings.api_limit,
    )

    click.echo("Ingestion completed!")


@cli.command("init-db")
def init_db() -> None:
    from mta.db import init_database

    settings = get_settings()
    click.echo(f"Initializing database: {settings.db_dsn}")

    init_database(settings.db_dsn)

    click.echo("Database initialized!")


if __name__ == "__main__":
    cli()
