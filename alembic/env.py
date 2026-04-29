# alembic/env.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
# this is the Alembic Config object
config = context.config

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── Import all models so Alembic can detect them ──────────────
from app.database import Base

# Register every model module on Base.metadata (no duplicates)
import app.models.guest               # noqa: F401
import app.models.room                # noqa: F401
import app.models.booking             # noqa: F401
import app.models.service             # noqa: F401
import app.models.booking_service     # noqa: F401
import app.models.restaurant_table    # noqa: F401
import app.models.restaurant_booking  # noqa: F401
import app.models.staff               # noqa: F401
import app.models.task                # noqa: F401
import app.models.whatsapp_thread     # noqa: F401
import app.models.whatsapp_message    # noqa: F401
import app.models.seasonal_price      # noqa: F401

target_metadata = Base.metadata

# ── Database URL from application settings ────────────────────
from app.config import settings


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run migrations in 'online' mode using an async engine."""
    # Grab the existing configuration section and override the URL
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()