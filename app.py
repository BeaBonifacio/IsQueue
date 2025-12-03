from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Data Structures
class StudentDictionary:
    def __init__(self):
        self.data = {}

    def set(self, key, value):
        self.data[key] = value

    def get(self, key):
        return self.data[key]

    def get_all(self):
        return dict(self.data)

    def clear(self):
        self.data = {}

class SubjectList:
    def __init__(self):
        self.items = []

    def add(self, subject, grade):
        self.items.append({'subject': subject, 'grade': float(grade)})

    def remove(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def get_all(self):
        return list(self.items)

    def clear(self):
        self.items = []

class Queue:
    def __init__(self, name):
        self.name = name
        self.items = []

    def enqueue(self, item):
        item['id'] = str(uuid.uuid4())
        item['position'] = len(self.items) + 1
        item['timestamp'] = datetime.now().isoformat()
        self.items.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.items.pop(0)
        return None

    def peek(self):
        return self.items[0] if not self.is_empty() else None

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def get_all(self):
        return list(self.items)

    def remove_by_id(self, item_id):
        for i, item in enumerate(self.items):
            if item.get('id') == item_id:
                removed_item = self.items.pop(i)
                # Update positions for remaining items
                for j in range(i, len(self.items)):
                    self.items[j]['position'] = j + 1
                return removed_item
        return None

# Global data structures
users = {}  # Store user data
student_dict = StudentDictionary()
subject_list = SubjectList()
stipend_queue = Queue('Stipend Release')
appeal_queue = Queue('Appeal')

# Campuses
CAMPUSES = [
    'LIMA Campus', 'Pablo Borbon', 'Alangilan', 'ARASOF Nasugbu', 'Lipa',
    'JPLPC Malvar', 'Lemery', 'Rosario', 'San Juan', 'Balayan', 'Lobo', 'Mabini'
]

# Programs
PROGRAMS = {
    'undergraduate': [
        'Bachelor of Science in Chemical Engineering (BSChE)',
        'Bachelor of Science in Food Engineering (BSFE)',
        'Bachelor of Science in Ceramics Engineering (BSCerE)',
        'Bachelor of Science in Metallurgical Engineering (BSMetE)',
        'Bachelor of Science in Civil Engineering (BSCE) (with specializations in Construction Engineering Management, Geotechnical Engineering, Structural Engineering, Transportation Engineering, and Water Resources Engineering)',
        'Bachelor of Science in Sanitary Engineering (BSSE)',
        'Bachelor of Science in Geodetic Engineering (BSGE)',
        'Bachelor of Science in Geological Engineering (BSGeoE)',
        'Bachelor of Science in Transportation Systems Engineering (BSTE)',
        'Bachelor of Science in Electrical Engineering (BSEE) (with specializations in Machine Automation and Process Control and Renewable Energy for Sustainable Development)',
        'Bachelor of Science in Computer Engineering (BSCpE)',
        'Bachelor of Science in Electronics Engineering (BSECE) (with specializations in Computer Communication, Microelectronics, and Telecommunications and Building Infrastructures)',
        'Bachelor of Science in Instrumentation and Control Engineering (BSICE)',
        'Bachelor of Science in Mechatronics Engineering (BSMexE)',
        'Bachelor of Science in Aerospace Engineering (BSAeE)',
        'Bachelor of Science in Biomedical Engineering (BSBioE)',
        'Bachelor of Science in Industrial Engineering (BSIE)',
        'Bachelor of Science in Mechanical Engineering (BSME)',
        'Bachelor of Science in Petroleum Engineering (BSPetE)',
        'Bachelor of Science in Automotive Engineering (BSAE)',
        'Bachelor of Science in Naval Architecture and Marine Engineering (BSNAME)',
        'Bachelor of Fine Arts and Design Major in Visual Communication',
        'Bachelor of Science in Architecture',
        'Bachelor of Science in Interior Design',
        'Bachelor of Science in Agriculture',
        'Bachelor of Science in Forestry',
        'Bachelor of Automotive Engineering Technology',
        'Bachelor of Civil Engineering Technology',
        'Bachelor of Computer Engineering Technology',
        'Bachelor of Drafting Engineering Technology',
        'Bachelor of Electrical Engineering Technology',
        'Bachelor of Electronics Engineering Technology',
        'Bachelor of Food Engineering Technology',
        'Bachelor of Instrumentation and Control Engineering Technology',
        'Bachelor of Mechanical Engineering Technology',
        'Bachelor of Mechatronics Engineering Technology',
        'Bachelor of Welding and Fabrication Engineering Technology',
        'Bachelor of Science in Criminology',
        'Bachelor of Science in Nursing',
        'Bachelor of Science in Nutrition and Dietetics',
        'Bachelor of Science in Public Health (Disaster Response)',
        'Bachelor of Science in Computer Science',
        'Bachelor of Science in Information Technology',
        'Bachelor of Science in Accountancy',
        'Bachelor of Science in Business Administration: Major in Business Economics',
        'Bachelor of Science in Business Administration: Major in Financial Management',
        'Bachelor of Science in Business Administration: Major in Human Resource Management',
        'Bachelor of Science in Business Administration: Major in Marketing Management',
        'Bachelor of Science in Business Administration: Major in Operations Management',
        'Bachelor of Science in Hospitality Management',
        'Bachelor of Science in Tourism Management',
        'Bachelor in Public Administration',
        'Bachelor of Science in Customs Administration',
        'Bachelor of Science in Entrepreneurship',
        'Bachelor of Science in English Language Studies',
        'Bachelor of Arts in Communication',
        'Bachelor of Science in Biology',
        'Bachelor of Science in Chemistry',
        'Bachelor of Science in Development Communication',
        'Bachelor of Science in Mathematics',
        'Bachelor of Science in Psychology',
        'Bachelor of Science in Fisheries and Aquatic Sciences',
        'Bachelor of Arts in English Language Studies',
        'Bachelor of Arts in Communication',
        'Bachelor of Science in Biology',
        'Bachelor of Science in Chemistry',
        'Bachelor of Science in Criminology',
        'Bachelor of Science in Development Communication',
        'Bachelor of Science in Mathematics',
        'Bachelor of Science in Psychology',
        'Bachelor of Science in Fisheries and Aquatic Sciences',
        'Bachelor of Elementary Education',
        'Bachelor of Early Childhood Education',
        'Bachelor of Secondary Education: Major in Science',
        'Bachelor of Secondary Education: Major in English',
        'Bachelor of Secondary Education: Major in Filipino',
        'Bachelor of Secondary Education: Major in Mathematics',
        'Bachelor of Secondary Education: Major in Social Studies',
        'Bachelor of Technology & Livelihood Education: Major in Home Economics',
        'Bachelor of Technical-Vocational Teacher Education: Major in Garments, Fashion and Design',
        'Bachelor of Technical-Vocational Teacher Education: Major in Electronics Technology',
        'Bachelor of Physical Education'
    ],
    'graduate': [
        'Doctor of Philosophy in Electronics Engineering (PhDECE)',
        'Doctor of Philosophy in Engineering Education (PhDEEd)',
        'Doctor of Philosophy in Engineering Management (PhDEM)',
        'Master of Science in Artificial Intelligence (MSAI)',
        'Master of Science in Advanced Manufacturing (MSAM)',
        'Master of Science in Computer Engineering (M.S.CpE)',
        'Master of Science in Construction Management (MSCM)',
        'Master of Science in Earthquake Engineering (MSEaE)',
        'Master of Science in Electronics Engineering (M.S.ECE)',
        'Master of Science in Engineering Management (MSEM)',
        'Master of Science in Energy Engineering (MSEgyE)',
        'Master of Science in Material Science and Engineering (MSMSE)',
        'Master of Science in Transportation Systems Engineering (MSTE)',
        'Master of Engineering in Civil Engineering (M.Engg.CE)',
        'Master of Engineering in Chemical Engineering (M.Engg.ChE)',
        'Master of Engineering in Computer Engineering (M.Engg.CpE)',
        'Master of Engineering in Electrical Engineering (M.Engg.EE)',
        'Master of Engineering in Electronics Engineering (M.Engg.ECE)',
        'Master of Engineering in Environmental Engineering (M.Engg.EnE)',
        'Master of Engineering in Industrial Engineering (M.Engg.IE)',
        'Master of Engineering in Mechanical Engineering (M.Engg.ME)',
        'Straight Master\'s to Doctorate in Electronics Engineering (SMD-ECE)',
        'Straight Bachelors to Masters in Electronics Engineering (SBM-ECE)',
        'Master in Urban Planning and Design',
        'Doctor of Business Administration',
        'Doctor of Public Administration',
        'Master of Business Administration',
        'Master of Public Administration',
        'Master in Disaster Risk Management',
        'Master in Port Management',
        'Master in Supply Chain Management',
        'Diploma in Disaster Risk Management (Non-Degree)',
        'Master of Science in Computer Science',
        'Master of Science in Information Technology',
        'Master of Science in Data Science',
        'Master in Information Technology',
        'Doctor of Philosophy in English major in Language and Literature',
        'Doctor of Philosophy in English',
        'Master of Arts in English major in Language and Literature',
        'Master of Science in Mathematics',
        'Master of Chemistry',
        'Master of Arts Development Studies',
        'Master of Science in Marine Biology',
        'Master of Development Communication',
        'Doctor of Technology',
        'Master of Technology',
        'Doctor of Education in Educational Management',
        'Doctor of Philosophy in Educational Management',
        'Doctor of Philosophy in Mathematics Education',
        'Master of Arts in Education: Major in Educational Management (Thesis/ Non-Thesis Program)',
        'Master of Arts in Education: Major in Mathematics Teaching',
        'Master of Arts in Education: Major in Science Teaching',
        'Master of Arts in Education: Major in English Language Teaching',
        'Master of Arts in Education: Major in Filipino Language Teaching',
        'Master of Arts in Education: Major in Physical Education',
        'Master of Arts in Education: Major in Psychology',
        'Master of Arts in Education: Major in Social Studies Teaching',
        'Master of Arts in Education: Major in Technology and Livelihood Education Teaching'
    ]
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Algorithms
def validate_input(student_data, subjects):
    steps = []
    steps.append({'text': 'Starting validation...', 'active': True})

    # Check SR Code format
    import re
    sr_code_regex = r'^\d{2}-\d{5}$'
    if not re.match(sr_code_regex, student_data['srCode']):
        steps.append({'text': '❌ Invalid SR Code format', 'error': True})
        return {'valid': False, 'steps': steps}

    steps.append({'text': '✅ SR Code format valid', 'completed': True})

    # Check required fields
    required_fields = ['name', 'year', 'program']
    for field in required_fields:
        if not student_data.get(field):
            steps.append({'text': f'❌ Missing required field: {field}', 'error': True})
            return {'valid': False, 'steps': steps}

    steps.append({'text': '✅ Required fields present', 'completed': True})

    # Check if subjects exist
    if not subjects:
        steps.append({'text': '❌ No subjects provided', 'error': True})
        return {'valid': False, 'steps': steps}

    steps.append({'text': '✅ Subjects provided', 'completed': True})

    # Validate grade ranges
    for subject in subjects:
        if subject['grade'] < 1 or subject['grade'] > 5:
            steps.append({'text': f'❌ Invalid grade for {subject["subject"]}: {subject["grade"]}', 'error': True})
            return {'valid': False, 'steps': steps}

    steps.append({'text': '✅ All grades within valid range (1-5)', 'completed': True})
    return {'valid': True, 'steps': steps}

def linear_search_failing_grades(subjects):
    steps = []
    steps.append({'text': '🔍 Starting grade analysis...', 'active': True})

    failing_subjects = []

    for subject in subjects:
        steps.append({'text': f'Checking {subject["subject"]}: {subject["grade"]}', 'active': True})

        if subject['grade'] >= 5.0:  # Fail grade (assuming 5.0 is fail)
            failing_subjects.append(subject)
            steps.append({'text': f'❌ {subject["subject"]} failed ({subject["grade"]} >= 5.0)', 'error': True})
        else:
            steps.append({'text': f'✅ {subject["subject"]} passed ({subject["grade"]} < 5.0)', 'completed': True})

    steps.append({'text': f'Grade analysis complete. {len(failing_subjects)} failing subjects found.', 'completed': True})
    return {'failing_subjects': failing_subjects, 'steps': steps}

def calculate_average_grade(subjects):
    if not subjects:
        return 0
    return sum(subject['grade'] for subject in subjects) / len(subjects)

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        user = users.get(session['user_id'])
        if user and user['role'] == 'student':
            return redirect(url_for('student_dashboard'))
        elif user and user['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = None
        for u in users.values():
            if u['email'] == email:
                user = u
                break

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            flash('Login successful!', 'success')
            if user['role'] == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password', 'error')

    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        # Check if user already exists
        for user in users.values():
            if user['email'] == email:
                flash('Email already registered', 'error')
                return redirect(url_for('signup'))

        user_id = str(uuid.uuid4())
        users[user_id] = {
            'id': user_id,
            'name': name,
            'email': email,
            'password': generate_password_hash(password),
            'role': role,
            'created_at': datetime.now().isoformat()
        }

        session['user_id'] = user_id
        flash('Account created successfully!', 'success')

        if role == 'student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('admin_dashboard'))

    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = users.get(session['user_id'])
    if not user or user['role'] != 'student':
        return redirect(url_for('login'))

    # Get student's position in queues
    stipend_position = None
    appeal_position = None

    for item in stipend_queue.get_all():
        if item.get('user_id') == session['user_id']:
            stipend_position = item['position']
            break

    for item in appeal_queue.get_all():
        if item.get('user_id') == session['user_id']:
            appeal_position = item['position']
            break

    return render_template('student_dashboard.html',
                         user=user,
                         campuses=CAMPUSES,
                         programs=PROGRAMS,
                         stipend_position=stipend_position,
                         appeal_position=appeal_position)

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = users.get(session['user_id'])
    if not user or user['role'] != 'admin':
        return redirect(url_for('login'))

    stipend_items = stipend_queue.get_all()
    appeal_items = appeal_queue.get_all()

    return render_template('admin_dashboard.html',
                         user=user,
                         stipend_queue=stipend_items,
                         appeal_queue=appeal_items,
                         total_students=len(stipend_items) + len(appeal_items))

@app.route('/submit_application', methods=['POST'])
def submit_application():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    user = users.get(session['user_id'])
    if not user or user['role'] != 'student':
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        # Collect form data
        student_data = {
            'user_id': session['user_id'],
            'srCode': request.form['srCode'],
            'name': request.form['studentName'],
            'year': request.form['yearLevel'] if request.form['yearLevel'] != 'others' else request.form['yearOther'],
            'program': request.form['program'],
            'campus': request.form['campus']
        }

        # Collect subjects
        subjects = []
        subject_names = request.form.getlist('subjectName[]')
        subject_grades = request.form.getlist('subjectGrade[]')

        for name, grade in zip(subject_names, subject_grades):
            if name and grade:
                subjects.append({'subject': name, 'grade': float(grade)})

        # Handle file uploads
        uploaded_files = []
        if 'requirements[]' in request.files:
            files = request.files.getlist('requirements[]')
            for file in files:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(file_path)
                    uploaded_files.append(filename)

        # Step 1: Input Validation
        validation = validate_input(student_data, subjects)

        if not validation['valid']:
            return jsonify({
                'success': False,
                'steps': validation['steps'],
                'message': 'Please correct the errors in your submission.'
            })

        # Step 2: Grade Analysis
        grade_analysis = linear_search_failing_grades(subjects)
        all_steps = validation['steps'] + grade_analysis['steps']

        # Calculate average grade
        average_grade = calculate_average_grade(subjects)

        # Prepare submission data
        submission_data = {
            'user_id': session['user_id'],
            'student_data': student_data,
            'subjects': subjects,
            'average_grade': average_grade,
            'uploaded_files': uploaded_files,
            'submitted_at': datetime.now().isoformat()
        }

        # Determine queue assignment
        has_failing_grades = len(grade_analysis['failing_subjects']) > 0

        if has_failing_grades:
            submission_data['failing_subjects'] = grade_analysis['failing_subjects']
            submission_data['status'] = 'appeal'
            appeal_queue.enqueue(submission_data)

            return jsonify({
                'success': True,
                'steps': all_steps,
                'message': 'You have failing grades. Your submission has been added to the Appeal Queue.',
                'queue': 'appeal',
                'position': submission_data['position']
            })
        else:
            submission_data['status'] = 'stipend'
            stipend_queue.enqueue(submission_data)

            return jsonify({
                'success': True,
                'steps': all_steps,
                'message': 'Congratulations! You qualify for stipend release.',
                'queue': 'stipend',
                'position': submission_data['position']
            })

    except Exception as e:
        return jsonify({'success': False, 'message': f'An error occurred: {str(e)}'}), 500

@app.route('/admin/process/<queue_type>/<item_id>', methods=['POST'])
def process_application(queue_type, item_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    user = users.get(session['user_id'])
    if not user or user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    queue = stipend_queue if queue_type == 'stipend' else appeal_queue
    item = queue.remove_by_id(item_id)

    if item:
        # Here you could add logic to mark as processed, send notifications, etc.
        return jsonify({'success': True, 'message': f'Application processed successfully'})
    else:
        return jsonify({'success': False, 'message': 'Application not found'}), 404

@app.route('/download/<filename>')
def download_file(filename):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        flash('File not found', 'error')
        return redirect(request.referrer or url_for('index'))

@app.route('/admin/validate/<queue_type>/<item_id>', methods=['POST'])
def validate_document(queue_type, item_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401

    user = users.get(session['user_id'])
    if not user or user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403

    queue = stipend_queue if queue_type == 'stipend' else appeal_queue
    validation_status = request.form.get('validated')
    admin_comment = request.form.get('admin_comment', '').strip()

    for item in queue.get_all():
        if item.get('id') == item_id:
            item['validated'] = validation_status
            if admin_comment:
                item['admin_comment'] = admin_comment

            # If appeal queue item is validated, move to stipend queue
            if queue_type == 'appeal' and validation_status == 'approved':
                item_copy = item.copy()
                item_copy['validated'] = 'approved'
                stipend_queue.enqueue(item_copy)
                queue.remove_by_id(item_id)
                return jsonify({'success': True, 'message': 'Document validated and moved to stipend queue'})

            return jsonify({'success': True, 'message': 'Document validation updated'})

    return jsonify({'success': False, 'message': 'Application not found'}), 404

if __name__ == '__main__':
    app.run(debug=True)
