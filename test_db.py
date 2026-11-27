from app.database import get_db_connection

connection = get_db_connection()

if connection and connection.is_connected():

    print("Database connection test passed!")

    connection.close()
    print("Database connection closed.")