import os
from sqlalchemy import create_engine,text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
engine=create_engine(DATABASE_URL)
try:
    with engine.connect() as connection:
        result = connection.execute(text("Select current_database()"))
        print("Connected to database:",result.scalar())
except Exception as e:
    print("Database connection failed:",e)