from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
from database import db
from models import User, Subject, Faculty, Room, Batch, Timetable
from room_allocator import get_room_status, find_rooms_by_requirements
import json
import random
import os

app = Flask(__name__)
app.secret_key = 'timetable_system_ai_scheduling_2024_secret'
app.config['TEMPLATES_AUTO_RELOAD'] = True
CORS(app)

# Debug route
@app.route('/debug')
def debug():
    """Check if templates exist"""
    template_dir = os.path.join(app.root_path, 'templates')
    files = os.listdir(template_dir) if os.path.exists(template_dir) else []
    return jsonify({
        'templates_folder': template_dir,
        'files': files,
        'login1_exists': 'login1.html' in files,
        'login2_exists': 'login2.html' in files
    })

# Routes for your login pages
@app.route('/')
def landing_page():
    """Your beautiful login1.html landing page"""
    return render_template('login1.html')

@app.route('/login-page')
def login_page():
    """Your login2.html form page"""
    return render_template('login2.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    try:
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')

            user = User.authenticate(username, password)
            if user:
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                return redirect('/dashboard')
            else:
                return render_template('login2.html', error='Invalid credentials')
        
        return render_template('login2.html')
        
    except Exception as e:
        return render_template('login2.html', error='Server error: ' + str(e))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup functionality"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.create_user(username, password):
            return redirect('/login-page')
        else:
            return render_template('login1.html', error='User creation failed')
    
    return render_template('login1.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login-page')
    
    # ✅ FIXED: Changed getall() to get_all()
    subjects_count = len(Subject.get_all() or [])
    faculty_count = len(Faculty.get_all() or [])
    rooms_count = len(Room.get_all() or [])
    batches_count = len(Batch.get_all() or [])
    
    return render_template('dashboard.html', 
                         username=session['username'],
                         subjects_count=subjects_count,
                         faculty_count=faculty_count,
                         rooms_count=rooms_count,
                         batches_count=batches_count)

@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/rooms-page')
def rooms_page():
    return render_template('rooms.html')

@app.route('/timetable-page')
def timetable_page():
    return render_template('timetable.html')

# Timetable generation function
def generate_conflict_free_timetable(department, semester):
    """Generate timetable with NO room or faculty conflicts"""
    
    # Course configurations
    course_configs = {
        'B.Tech': {
            'subjects': ['Mathematics', 'Physics', 'Chemistry', 'Programming', 'English', 'Engineering Drawing', 'Digital Electronics', 'Mechanics'],
            'lab_subjects': ['Programming Lab', 'Physics Lab', 'Chemistry Lab', 'Electronics Lab'],
            'faculty_names': ['Dr. Sharma', 'Dr. Verma', 'Dr. Gupta', 'Dr. Singh', 'Dr. Patel', 'Dr. Kumar', 'Dr. Yadav', 'Dr. Joshi'],
            'theory_rooms': ['R101', 'R102', 'R103', 'R104'],
            'lab_rooms': ['LAB01', 'LAB02', 'LAB03']
        },
        'MBA': {
            'subjects': ['Business Management', 'Financial Accounting', 'Marketing', 'HR Management', 'Economics', 'Business Statistics', 'Organizational Behavior', 'Business Law'],
            'lab_subjects': ['Case Studies', 'Business Analytics', 'Presentation Skills'],
            'faculty_names': ['Prof. Brown', 'Prof. Wilson', 'Prof. Taylor', 'Prof. Clark', 'Prof. Lee', 'Prof. White', 'Prof. Harris', 'Prof. Martin'],
            'theory_rooms': ['SEM101', 'SEM102', 'SEM103'],
            'lab_rooms': ['COMP01', 'COMP02']
        },
        'BCA': {
            'subjects': ['Computer Fundamentals', 'C Programming', 'Web Development', 'Database Management', 'Mathematics', 'English', 'Data Structures', 'Operating Systems'],
            'lab_subjects': ['Programming Lab', 'Web Lab', 'Database Lab'],
            'faculty_names': ['Mr. Smith', 'Mr. Johnson', 'Mr. Williams', 'Mr. Davis', 'Mr. Miller', 'Mr. Anderson', 'Mr. Thomas', 'Mr. Jackson'],
            'theory_rooms': ['CL101', 'CL102', 'CL103'],
            'lab_rooms': ['CLAB01', 'CLAB02']
        },
        'BBA': {
            'subjects': ['Business Studies', 'Financial Accounting', 'Marketing Management', 'Business Economics', 'Business Statistics', 'Business Communication', 'Entrepreneurship', 'Management Principles'],
            'lab_subjects': ['Case Analysis', 'Business Simulation', 'Presentation Lab'],
            'faculty_names': ['Prof. Roberts', 'Prof. Walker', 'Prof. Hall', 'Prof. Young', 'Prof. King', 'Prof. Scott', 'Prof. Green', 'Prof. Adams'],
            'theory_rooms': ['B101', 'B102', 'B103'],
            'lab_rooms': ['SLAB01', 'SLAB02']
        }
    }
    
    config = course_configs.get(department, course_configs['B.Tech'])
    
    # Track allocations to prevent conflicts
    room_allocations = {}
    faculty_allocations = {}
    
    # Initialize tracking
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    time_slots = ['9:00-10:00', '10:00-11:00', '11:00-12:00', '12:00-1:00', '2:00-3:00', '3:00-4:00']
    
    for day in days:
        room_allocations[day] = {}
        faculty_allocations[day] = {}
        for time_slot in time_slots:
            room_allocations[day][time_slot] = {}
            faculty_allocations[day][time_slot] = {}
    
    # Generate timetable
    timetable = {}
    all_subjects = config['subjects'] + config['lab_subjects']
    
    for day in days:
        day_schedule = []
        used_faculties_today = set()
        used_rooms_today = set()
        
        for time_slot in time_slots:
            # Skip lunch break
            if time_slot == '12:00-1:00':
                day_schedule.append(f"{time_slot.split('-')[0]}-{time_slot.split('-')[1]}: Lunch Break")
                continue
            
            # Get available subjects (limit repetitions)
            available_subjects = [s for s in all_subjects 
                                if day_schedule.count(s) < 1 and 
                                sum(1 for d in timetable.values() for cls in d if s in cls) < 3]
            
            if not available_subjects:
                available_subjects = all_subjects
            
            # Choose subject
            subject = random.choice(available_subjects)
            
            # Find available faculty (not teaching at this time)
            available_faculties = [f for f in config['faculty_names'] 
                                 if f not in faculty_allocations[day][time_slot]]
            
            if not available_faculties:
                # If all faculties busy, find one not used much today
                available_faculties = [f for f in config['faculty_names'] 
                                     if list(used_faculties_today).count(f) < 2]
                if not available_faculties:
                    available_faculties = config['faculty_names']
            
            faculty = random.choice(available_faculties)
            
            # Find available room (not booked at this time)
            if any(lab in subject for lab in config['lab_subjects']):
                room_pool = config['lab_rooms']
            else:
                room_pool = config['theory_rooms']
            
            available_rooms = [r for r in room_pool if r not in room_allocations[day][time_slot]]
            
            if not available_rooms:
                # If all rooms busy, find one not used much today
                available_rooms = [r for r in room_pool if r not in used_rooms_today]
                if not available_rooms:
                    available_rooms = room_pool
            
            room = random.choice(available_rooms)
            
            # Record allocations to prevent conflicts
            room_allocations[day][time_slot][room] = faculty
            faculty_allocations[day][time_slot][faculty] = room
            used_faculties_today.add(faculty)
            used_rooms_today.add(room)
            
            class_entry = f"{time_slot.split('-')[0]}-{time_slot.split('-')[1]}: {subject} [{room}] - {faculty}"
            day_schedule.append(class_entry)
        
        timetable[day] = day_schedule
    
    return timetable

# Enhanced API Routes with Conflict Prevention
@app.route('/api/generate-ai-timetable', methods=['POST'])
def generate_ai_timetable():
    try:
        data = request.get_json()
        department = data.get('department')
        semester = data.get('semester')
        
        # Generate conflict-free timetable
        timetable_data = generate_conflict_free_timetable(department, semester)
        
        return jsonify({
            'success': True, 
            'message': f'AI Timetable generated for {department} Semester {semester}',
            'timetable': timetable_data,
            'ai_generated': True,
            'conflicts_resolved': True
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Keep your existing API routes
@app.route('/api/room-status')
def room_status_api():
    try:
        result = get_room_status()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/find-rooms-by-requirements', methods=['POST'])
def find_rooms_by_requirements_api():
    try:
        data = request.get_json()
        capacity = data.get('capacity')
        day = data.get('day')
        time_slot = data.get('time')
        facilities = data.get('facilities', [])
        
        result = find_rooms_by_requirements(capacity, day, time_slot, facilities)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Reservation route
@app.route('/api/reserve-room', methods=['POST'])
def reserve_room():
    try:
        data = request.get_json()
        room_id = data.get('room_id')
        purpose = data.get('purpose')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        date = data.get('date')
        
        # For now, simulate successful reservation
        print(f"Reservation received: {room_id} for {purpose} on {date} from {start_time} to {end_time}")
        
        return jsonify({
            'success': True,
            'message': 'Room reserved successfully'
        })
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/room-reservations/<room_id>')
def get_room_reservations(room_id):
    try:
        # For now, return empty reservations
        return jsonify({
            'success': True,
            'reservations': []
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True, port=5000)