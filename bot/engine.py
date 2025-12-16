# engine.py

import os
from sqlalchemy import create_engine

username = os.getenv('POSTGRES_USER', 'botuser')
password = os.getenv('POSTGRES_PASSWORD', 'botpass')
host = os.getenv('POSTGRES_HOST', 'bot_postgres')
port = os.getenv('POSTGRES_PORT', '5432')
database = os.getenv('POSTGRES_DB', 'botdb')

engine = create_engine(f"postgresql+psycopg2://{username}:{password}@{host}:{port}/{database}")
