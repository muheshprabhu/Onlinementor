from flask import Flask, request, jsonify, send_from_directory, session
from flask_mysqldb import MySQL
import hashlib
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_flask_secret_key_here'

# MySQL config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Muhesh@2005'
app.config['MYSQL_DB'] = 'mentor'
mysql = MySQL(app)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# -------- Serve Pages --------
@app.route('/')
def index():
    return send_from_directory('frontend-html-files', 'index.html')

@app.route('/login.html')
def login_page():
    return send_from_directory('frontend-html-files', 'login.html')
@app.route('/register.html')
def register_page():
    return send_from_directory('frontend-html-files', 'register.html')
@app.route('/learner-dashboard.html')
def learner_dashboard():
    return send_from_directory('frontend-html-files', 'learner-dashboard.html')
@app.route('/mentor-dashboard.html')
def mentor_dashboard():
    return send_from_directory('frontend-html-files', 'mentor-dashboard.html')
@app.route('/manage-sessions.html')
def manage_sessions():
    return send_from_directory('frontend-html-files', 'manage-sessions.html')
@app.route('/create-session.html')
def create_session_page():
    return send_from_directory('frontend-html-files', 'create-session.html')
@app.route('/upload-video.html')
def upload_video_page():
    return send_from_directory('frontend-html-files', 'upload-video.html')
@app.route('/support.html')
def support_page():
    return send_from_directory('frontend-html-files', 'support.html')
@app.route('/feedback.html')
def feedback_page():
    return send_from_directory('frontend-html-files', 'feedback.html')
@app.route('/payment.html')
def payment_page():
    return send_from_directory('frontend-html-files', 'payment.html')
@app.route('/earnings.html')
def earnings_page():
    return send_from_directory('frontend-html-files', 'earnings.html')
@app.route('/profile.html')
def profile_page():
    return send_from_directory('frontend-html-files', 'profile.html')
@app.route('/explore.html')
def explore_page():
    return send_from_directory('frontend-html-files', 'explore.html')
@app.route('/session.html')
def session_page():
    return send_from_directory('frontend-html-files', 'session.html')
@app.route('/watch.html')
def watch_page():
    return send_from_directory('frontend-html-files', 'watch.html')

# --------- API Endpoints (Data Save/Update) ---------
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,%s)", (
        data.get('name'), data.get('email'), hash_password(data.get('password')), data.get('role')
    ))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, role FROM users WHERE email=%s AND password_hash=%s", (
        data.get('email'), hash_password(data.get('password'))
    ))
    user = cur.fetchone()
    cur.close()
    if user:
        session['user_id'] = user[0]
        session['user_name'] = user[1]
        session['user_role'] = user[2]
        return jsonify(success=True, user_id=user[0], name=user[1], role=user[2])
    else:
        return jsonify(success=False, message="Incorrect credentials")

@app.route('/api/create-session', methods=['POST'])
def api_create_session():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO sessions (title, date, time, location, description, mentor_id) VALUES (%s,%s,%s,%s,%s,%s)",
        (data.get('title'), data.get('date'), data.get('time'), data.get('location'), data.get('description'), data.get('mentor_id')))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/api/manage-sessions', methods=['POST'])
def api_manage_sessions():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("UPDATE sessions SET title=%s, date=%s, time=%s, location=%s WHERE id=%s",
        (data.get('title'), data.get('date'), data.get('time'), data.get('location'), data.get('id')))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO feedback (user_id, rating, comments) VALUES (%s,%s,%s)", (
        data.get('user_id'), data.get('rating'), data.get('comments')
    ))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/api/support', methods=['POST'])
def api_support():
    data = request.json
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO support_requests (user_id, message) VALUES (%s, %s)",
        (data.get('user_id'), data.get('message')))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/api/upload-video', methods=['POST'])
def api_upload_video():
    session_id = request.form.get('session_id')
    video = request.files.get('video')
    filename = secure_filename(video.filename)
    path = os.path.join('uploaded_videos', filename)
    os.makedirs('uploaded_videos', exist_ok=True)
    video.save(path)
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO videos (session_id, filename) VALUES (%s, %s)", (session_id, filename))
    mysql.connection.commit()
    cur.close()
    return jsonify(success=True)

@app.route('/uploaded_videos/<filename>')
def uploaded_videos(filename):
    return send_from_directory('uploaded_videos', filename)

# Extend similarly for profile, payment, earnings, etc. as needed

if __name__ == '__main__':
    app.run(debug=True)
