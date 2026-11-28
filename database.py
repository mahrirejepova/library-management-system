import mysql.connector


def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Mahri12345",
        database="library_db"
    )

    return connection