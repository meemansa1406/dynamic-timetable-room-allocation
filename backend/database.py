import mysql.connector
from mysql.connector import Error
import json

class Database:
    def __init__(self):
        self.host = 'localhost'
        self.user = 'root'
        self.password = 'jkrmr@12111$'
        self.database = 'timetable_system'
        self.connection = None
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return self.connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None
    
    def execute_query(self, query, params=None):
        connection = self.connect()
        if connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(query, params or ())
                if query.strip().lower().startswith('select'):
                    result = cursor.fetchall()
                else:
                    connection.commit()
                    result = cursor.lastrowid
                return result
            except Error as e:
                print(f"Error executing query: {e}")
                return None
            finally:
                cursor.close()
                connection.close()
        return None

# Global database instance
db = Database()

def get_db_connection():
    """Function for room_allocator.py compatibility"""
    return db.connect()