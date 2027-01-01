"""Tests use their own database, so they never delete your trips."""

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from trip_agent.config import load_settings
from trip_agent.db import Store, connect, reset


@pytest.fixture(scope="session")
def test_url():
    url = load_settings().database_url
    name = conninfo_to_dict(url)["dbname"] + "_test"
    with psycopg.connect(url, autocommit=True, connect_timeout=5) as admin:
        admin.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(name)))
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    yield make_conninfo(url, dbname=name)
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


@pytest.fixture
def store(test_url):
    with connect(test_url) as conn:
        reset(conn)
        yield Store(conn)
