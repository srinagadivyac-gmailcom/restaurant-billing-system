import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def connect_database():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "RestaurantBillingSystem")
        )
        return conn
    except mysql.connector.Error as err:
        print("Database connection error:", err)
        return None
