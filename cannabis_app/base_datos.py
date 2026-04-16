import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cannabis_demo.db")

_SCHEMAS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema_genomico.sql"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema_fenotipos_regulatorio.sql"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "schema_semillas.sql"),
]


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def inicializar_schemas():
    """Aplica todos los schemas adicionales (CREATE TABLE IF NOT EXISTS) al arrancar la app."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        for path in _SCHEMAS:
            if os.path.exists(path):
                with open(path) as f:
                    conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


# Alias de compatibilidad — main.py anterior lo llamaba así
inicializar_schema_genomico = inicializar_schemas
