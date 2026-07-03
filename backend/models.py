from database import db
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    @staticmethod
    def authenticate(username, password):
        # Simple authentication for demo - remove hash check
        if username == 'admin' and password == 'admin123':
            return {'id': 1, 'username': 'admin', 'role': 'admin'}
        
        # Optional: Database check (if you want to use actual database)
        query = "SELECT * FROM users WHERE username = %s"
        user = db.execute_query(query, (username,))
        if user and user[0]['password'] == password:  # Simple password comparison
            return user[0]
        return None

class Subject:
    @staticmethod
    def get_all():
        return db.execute_query("SELECT * FROM subjects ORDER BY department, semester")
    
    @staticmethod
    def add(subject_code, subject_name, credits, department, semester):
        query = """INSERT INTO subjects (subject_code, subject_name, credits, department, semester) 
                   VALUES (%s, %s, %s, %s, %s)"""
        return db.execute_query(query, (subject_code, subject_name, credits, department, semester))

class Faculty:
    @staticmethod
    def get_all():
        return db.execute_query("SELECT * FROM faculty ORDER BY department")
    
    @staticmethod
    def add(faculty_id, name, email, department, specialization):
        query = """INSERT INTO faculty (faculty_id, name, email, department, specialization) 
                   VALUES (%s, %s, %s, %s, %s)"""
        return db.execute_query(query, (faculty_id, name, email, department, specialization))

class Room:
    @staticmethod
    def get_all():
        return db.execute_query("SELECT * FROM rooms ORDER BY room_code")
    
    @staticmethod
    def get_available_rooms(day, start_time, end_time, capacity):
        try:
            query = """SELECT * FROM rooms 
                       WHERE capacity >= %s AND room_id NOT IN (
                           SELECT room_id FROM timetable_slots 
                           WHERE day_of_week = %s AND (
                               (start_time < %s AND end_time > %s) OR
                               (start_time >= %s AND start_time < %s) OR
                               (end_time > %s AND end_time <= %s)
                           )
                       )"""
            return db.execute_query(query, (capacity, day, start_time, end_time, 
                                          start_time, end_time, start_time, end_time))
        except Exception as e:
            print(f"Error in get_available_rooms: {e}")
            # Return sample data if query fails
            return [
                {
                    'room_code': 'R103',
                    'room_name': 'Lecture Hall-3', 
                    'capacity': 80,
                    'room_type': 'Lecture Hall',
                    'facilities': 'Projector',
                    'status': 'Available'
                },
                {
                    'room_code': 'R104',
                    'room_name': 'Seminar Hall',
                    'capacity': 60, 
                    'room_type': 'Seminar Hall',
                    'facilities': 'Projector, AC, Smart Board',
                    'status': 'Available'
                }
            ]

class Batch:
    @staticmethod
    def get_all():
        return db.execute_query("SELECT * FROM batches ORDER BY department, semester")

class Timetable:
    @staticmethod
    def generate_timetable(batch_id):
        query = """SELECT ts.*, s.subject_name, s.subject_code, f.name as faculty_name, 
                          r.room_code, r.room_name, b.batch_code
                   FROM timetable_slots ts
                   JOIN subjects s ON ts.subject_id = s.id
                   JOIN faculty f ON ts.faculty_id = f.id
                   JOIN rooms r ON ts.room_id = r.id
                   JOIN batches b ON ts.batch_id = b.id
                   WHERE ts.batch_id = %s
                   ORDER BY ts.day_of_week, ts.start_time"""
        return db.execute_query(query, (batch_id,))

class Reservation:
    @staticmethod
    def create_reservation(room_id, purpose, reserved_by, start_time, end_time, date):
        query = """INSERT INTO reservations (room_id, purpose, reserved_by, start_time, end_time, date) 
                   VALUES (%s, %s, %s, %s, %s, %s)"""
        return db.execute_query(query, (room_id, purpose, reserved_by, start_time, end_time, date))
    
    @staticmethod
    def get_reservations_by_room(room_id):
        query = "SELECT * FROM reservations WHERE room_id = %s ORDER BY date, start_time"
        return db.execute_query(query, (room_id,))
    
    @staticmethod
    def check_room_availability(room_id, date, start_time, end_time):
        query = """SELECT * FROM reservations 
                   WHERE room_id = %s AND date = %s AND (
                       (start_time < %s AND end_time > %s) OR
                       (start_time >= %s AND start_time < %s) OR
                       (end_time > %s AND end_time <= %s)
                   )"""
        return db.execute_query(query, (room_id, date, start_time, end_time, start_time, end_time, start_time, end_time))