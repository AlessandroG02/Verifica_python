import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Configurazione Database MySQL

MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'Trentungennaio31!')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'eventi_db')

