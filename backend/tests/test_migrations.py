"""Run the real Alembic migration and verify it matches the ORM models.

Uses SQLite by default; set SENTINEL_TEST_POSTGRES_URL to also run against PostgreSQL.
"""
import os

import pytest
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect

import app.models  # noqa: F401
from alembic import command
from app.db.session import Base

PG_URL = os.environ.get("SENTINEL_TEST_POSTGRES_URL")
URLS = [pytest.param("sqlite", id="sqlite")]
if PG_URL:
    URLS.append(pytest.param(PG_URL, id="postgres"))


def _config(connection) -> Config:
    cfg = Config(os.path.join(os.path.dirname(__file__), "..", "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(os.path.dirname(__file__), "..", "alembic"))
    cfg.attributes["connection"] = connection
    return cfg


@pytest.fixture(params=URLS)
def engine(request, tmp_path):
    url = f"sqlite:///{tmp_path / 'mig.db'}" if request.param == "sqlite" else request.param
    eng = create_engine(url)
    if request.param != "sqlite":  # start from a clean schema
        with eng.begin() as c:
            c.exec_driver_sql("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
    yield eng
    eng.dispose()


def test_upgrade_matches_models_and_downgrades(engine):
    with engine.begin() as conn:
        command.upgrade(_config(conn), "head")
    expected = set(Base.metadata.tables)
    assert expected <= set(inspect(engine).get_table_names())

    with engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == [], f"migration drifted from models: {diff}"

    with engine.begin() as conn:
        command.downgrade(_config(conn), "base")
    assert set(inspect(engine).get_table_names()) <= {"alembic_version"}
