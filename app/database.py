
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
from typing import Any

# Load environment variables
load_dotenv()

# Database connection function
def get_db_connection() -> Any:

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        if connection.is_connected():
            return connection
        
        raise RuntimeError("MySQL database connection could not be established")

    except Error as e:
        print(f"Database connection error: {e}")
        raise RuntimeError(f"Database connection error: {e}") from e
