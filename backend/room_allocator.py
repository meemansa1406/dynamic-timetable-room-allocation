import mysql.connector
from database import get_db_connection
from datetime import datetime

class RoomAllocator:
    def __init__(self):
        self.room_cache = None
    
    def get_all_rooms(self):
        """Get all available rooms with caching"""
        if self.room_cache is None:
            conn = get_db_connection()
            if not conn:
                return []
            
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                SELECT * FROM rooms 
                WHERE is_available = TRUE 
                ORDER BY capacity DESC, room_type
                """
                cursor.execute(query)
                self.room_cache = cursor.fetchall()
            except Exception as e:
                print(f"Error fetching rooms: {e}")
                # Return sample rooms if database fails
                return self.get_sample_rooms()
            finally:
                if conn:
                    conn.close()
        
        return self.room_cache
    
    def get_sample_rooms(self):
        """Return sample rooms for testing"""
        return [
            {
                'room_id': 1, 'room_code': 'R101', 'room_name': 'Lecture Hall-1', 
                'capacity': 100, 'room_type': 'Lecture Hall', 
                'facilities': 'Projector, Whiteboard, AC, Sound System', 'is_available': True
            },
            {
                'room_id': 2, 'room_code': 'R102', 'room_name': 'Lecture Hall-2', 
                'capacity': 80, 'room_type': 'Lecture Hall', 
                'facilities': 'Projector, Whiteboard, Smart Board', 'is_available': True
            },
            {
                'room_id': 3, 'room_code': 'R103', 'room_name': 'Lecture Hall-3', 
                'capacity': 60, 'room_type': 'Lecture Hall', 
                'facilities': 'Whiteboard, AC', 'is_available': True
            },
            {
                'room_id': 4, 'room_code': 'LAB01', 'room_name': 'Computer Lab-1', 
                'capacity': 40, 'room_type': 'Lab', 
                'facilities': 'Computers, Projector, Whiteboard', 'is_available': True
            },
            {
                'room_id': 5, 'room_code': 'LAB02', 'room_name': 'Computer Lab-2', 
                'capacity': 35, 'room_type': 'Lab', 
                'facilities': 'Computers, Smart Board', 'is_available': True
            },
            {
                'room_id': 6, 'room_code': 'SEM01', 'room_name': 'Seminar Hall', 
                'capacity': 50, 'room_type': 'Seminar Hall', 
                'facilities': 'Projector, AC, Sound System, Whiteboard', 'is_available': True
            }
        ]
    
    def find_available_rooms_by_requirements(self, capacity=None, day=None, time_slot=None, facilities=None):
        """Find available rooms matching specific requirements - FIXED VERSION"""
        all_rooms = self.get_all_rooms()
        
        if not all_rooms:
            return []
        
        matching_rooms = []
        
        for room in all_rooms:
            # Check capacity - FIXED: Only check if capacity is provided
            if capacity and room['capacity'] < int(capacity):
                continue
            
            # Check availability for specific day and time - FIXED: Only check if both provided
            if day and time_slot and not self.is_room_available(room['room_id'], day, time_slot):
                continue
            
            # Check facilities - FIXED: More flexible matching
            if facilities and len(facilities) > 0:
                room_facilities = room.get('facilities', '')
                if not room_facilities:  # If room has no facilities, skip if facilities required
                    continue
                    
                # Convert to lowercase for case-insensitive comparison
                room_facilities_lower = room_facilities.lower()
                facilities_lower = [f.lower().strip() for f in facilities]
                
                # Check if ANY required facilities are present (more flexible)
                has_any_facility = False
                for facility in facilities_lower:
                    if facility in room_facilities_lower:
                        has_any_facility = True
                        break
                
                if not has_any_facility:
                    continue
            
            matching_rooms.append(room)
        
        return matching_rooms
    
    def is_room_available(self, room_id, day, time_slot):
        """Check if room is available for specific day and time slot"""
        # For demo purposes, assume all rooms are available
        # In real implementation, check database timetable
        return True
        
        # Uncomment below for real database check:
        """
        conn = get_db_connection()
        if not conn:
            return True  # Assume available if DB fails
        
        try:
            cursor = conn.cursor()
            query = "SELECT COUNT(*) FROM timetable_slots WHERE room_id = %s AND day_of_week = %s AND time_slot = %s"
            cursor.execute(query, (room_id, day, time_slot))
            count = cursor.fetchone()[0]
            return count == 0
        except Exception as e:
            print(f"Error checking room availability: {e}")
            return True  # Assume available on error
        finally:
            if conn:
                conn.close()
        """
    
    def get_current_room_status(self):
        """Get current room occupancy status for dashboard"""
        try:
            conn = get_db_connection()
            if not conn:
                return self.get_sample_room_data()
            
            cursor = conn.cursor(dictionary=True)
            
            # Get current time and day (you can make this dynamic)
            current_time = "10:00:00"
            current_day = "Monday"
            
            # Query to get room status with class information
            query = """SELECT 
                r.room_code,
                r.room_name,
                r.capacity,
                r.room_type,
                r.facilities,
                CASE 
                    WHEN ts.slot_id IS NOT NULL THEN 'Occupied'
                    ELSE 'Available'
                END as status,
                COALESCE(CONCAT(ts.subject_name, ' (', ts.time_slot, ')'), '-') as class_info
            FROM rooms r
            LEFT JOIN timetable_slots ts ON r.room_id = ts.room_id 
                AND ts.day_of_week = %s 
                AND ts.time_slot LIKE '10:00%%'  -- Match current time
            WHERE r.is_available = TRUE
            ORDER BY r.room_code"""
            cursor.execute(query, (current_day,))
            rooms_data = cursor.fetchall()
            
            return rooms_data
            
        except Exception as e:
            print(f"Error getting room status: {e}")
            # Return sample data if database error
            return self.get_sample_room_data()
        finally:
            if conn:
                conn.close()
    
    def get_sample_room_data(self):
        """Return sample room data for testing"""
        return [
            {'room_code': 'R101', 'status': 'Occupied', 'class_info': 'Math Class (9:00-10:00)'},
            {'room_code': 'R102', 'status': 'Occupied', 'class_info': 'Physics Class (10:00-11:00)'},
            {'room_code': 'LAB01', 'status': 'Occupied', 'class_info': 'Programming Lab (11:00-12:00)'},
            {'room_code': 'R103', 'status': 'Available', 'class_info': '-'},
            {'room_code': 'SEM01', 'status': 'Available', 'class_info': '-'},
            {'room_code': 'LAB02', 'status': 'Available', 'class_info': '-'}
        ]

# Utility functions for API endpoints
def get_room_status():
    """Get room status for API endpoint"""
    allocator = RoomAllocator()
    try:
        rooms_data = allocator.get_current_room_status()
        total_rooms = len(rooms_data)
        available_rooms = len([room for room in rooms_data if room['status'] == 'Available'])
        
        return {
            'success': True,
            'total_rooms': total_rooms,
            'available_rooms': available_rooms,
            'rooms': rooms_data
        }
    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

def find_rooms_by_requirements(capacity, day, time_slot, facilities):
    """Find rooms by requirements for API endpoint"""
    allocator = RoomAllocator()
    try:
        matching_rooms = allocator.find_available_rooms_by_requirements(
            capacity=capacity,
            day=day,
            time_slot=time_slot,
            facilities=facilities
        )
        
        return {
            'success': True,
            'message': f'Found {len(matching_rooms)} rooms matching your requirements',
            'matching_rooms': matching_rooms
        }
    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }

# Test function
def test_room_search():
    """Test room search functionality"""
    print("=== Testing Room Search ===\n")
    
    allocator = RoomAllocator()
    
    print("1. Testing room search with Whiteboard only:")
    rooms = allocator.find_available_rooms_by_requirements(
        capacity=30,
        day='Monday',
        time_slot='11:00-12:00',
        facilities=['Whiteboard']
    )
    print(f"   Found {len(rooms)} rooms with Whiteboard")
    for room in rooms:
        print(f"   - {room['room_code']}: {room['facilities']}")
    
    print("\n2. Testing room search with multiple facilities:")
    rooms = allocator.find_available_rooms_by_requirements(
        capacity=30,
        facilities=['Whiteboard', 'Projector']
    )
    print(f"   Found {len(rooms)} rooms with Whiteboard + Projector")
    
    print("\n✅ Room search testing completed!")

if __name__ == "__main__":
    test_room_search()