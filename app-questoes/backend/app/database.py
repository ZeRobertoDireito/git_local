import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQUIVO_DB = os.path.join(BASE_DIR, "banco_questoes.db")


def conectar() -> sqlite3.Connection:
    """Abre e retorna uma conexão ativa com o banco de dados SQLite."""
    conn = sqlite3.connect(ARQUIVO_DB, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
