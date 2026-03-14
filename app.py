from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///blood_donation.db')
if app.config['SQLALCHEMY_DATABASE_URI'].startswith("postgres://"):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'donor' or 'recipient'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    dob = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    weight = db.Column(db.Float, nullable=False)
    last_donation = db.Column(db.Date, nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    points = db.Column(db.Integer, default=0)
    
    @property
    def is_eligible(self):
        if not self.last_donation:
            return True
        from datetime import date
        days_since = (date.today() - self.last_donation).days
        return days_since >= 90 and (self.weight >= 50 if self.weight else True)

    @property
    def next_eligible_date(self):
        if not self.last_donation:
            return None
        from datetime import timedelta
        return self.last_donation + timedelta(days=90)

class BloodRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    patient_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    urgency = db.Column(db.String(20), nullable=False)
    hospital = db.Column(db.Text, nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(20), nullable=False)
    date_needed = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='Open') # Open, Fulfilled, Closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # GPS location fields
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    address = db.Column(db.Text, nullable=True)  # Full address from GPS
    is_emergency = db.Column(db.Boolean, default=False)

# Blood Compatibility Matrix (Recipient <- Donor)
BLOOD_COMPATIBILITY = {
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'A-': ['A-', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'B-': ['B-', 'O-'],
    'AB+': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
    'AB-': ['AB-', 'A-', 'B-', 'O-'],
    'O+': ['O+', 'O-'],
    'O-': ['O-']
}

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form['fullname']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        if role == 'donor' and not session.get('eligible'):
            flash('Please check your eligibility before registering as a donor.', 'warning')
            return redirect(url_for('eligibility'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password)
        new_user = User(fullname=fullname, email=email, password=hashed_pw, role=role)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            if user.role == 'donor' and not session.get('eligible'):
                flash('Please check your eligibility again before logging in as a donor.', 'warning')
                return redirect(url_for('eligibility'))

            session['user_id'] = user.id
            session['username'] = user.fullname
            flash(f"Welcome back, {session['username']}! Your activity makes a real difference.", 'success')
            session['role'] = user.role
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if session['role'] == 'donor':
        donor = Donor.query.filter_by(user_id=session['user_id']).first()
        my_requests = BloodRequest.query.filter_by(user_id=session['user_id']).all()
        
        # Get all open requests for other people (matching compatibility)
        all_requests = BloodRequest.query.filter_by(status='Open')\
            .filter(BloodRequest.user_id != session['user_id'])\
            .order_by(BloodRequest.is_emergency.desc(), BloodRequest.created_at.desc())\
            .all()
            
        requests = []
        if donor:
            for req in all_requests:
                compatible_donors = BLOOD_COMPATIBILITY.get(req.blood_group, [])
                if donor.blood_group in compatible_donors:
                    requests.append(req)
        else:
            requests = all_requests
            
        return render_template('donor_dashboard.html', requests=requests, my_requests=my_requests, donor=donor)
    else:
        my_requests = BloodRequest.query.filter_by(user_id=session['user_id']).all()
        return render_template('recipient_dashboard.html', requests=my_requests)

@app.route('/all_requests')
def all_requests():
    # Publicly view active and fulfilled blood requests
    # Shows Open first, then Fulfilled, ordered by creation date
    requests = BloodRequest.query.filter(BloodRequest.status.in_(['Open', 'Fulfilled']))\
        .order_by(BloodRequest.status.desc(), BloodRequest.created_at.desc())\
        .all()
    return render_template('all_requests.html', requests=requests)

@app.route('/complete_request/<int:id>', methods=['POST'])
def complete_request(id):
    if 'user_id' not in session:
        flash('Session expired. Please login again.', 'warning')
        return redirect(url_for('login'))
    
    password = request.form.get('password')
    if not password:
        flash('Action failed: Password is required to confirm this action.', 'danger')
        return redirect(url_for('dashboard'))

    user = db.session.get(User, session['user_id'])
    if not user:
        flash('User account not found.', 'danger')
        return redirect(url_for('logout'))
    
    if not check_password_hash(user.password, password):
        flash('Incorrect password. Please try again with the password you use to login.', 'danger')
        return redirect(url_for('dashboard'))

    req = BloodRequest.query.get_or_404(id)
    if req.user_id == session['user_id']:
        req.status = 'Fulfilled'
        db.session.commit()
        flash('Success! Blood donation request marked as fulfilled.', 'success')
    else:
        flash('Unauthorized: You can only manage your own requests.', 'danger')
    return redirect(url_for('dashboard'))

@app.route('/delete_request/<int:id>', methods=['POST'])
def delete_request(id):
    if 'user_id' not in session:
        flash('Session expired. Please login again.', 'warning')
        return redirect(url_for('login'))
    
    password = request.form.get('password')
    if not password:
        flash('Action failed: Password is required to delete this request.', 'danger')
        return redirect(url_for('dashboard'))

    user = db.session.get(User, session['user_id'])
    if not user:
        return redirect(url_for('logout'))
    
    if not check_password_hash(user.password, password):
        flash('Incorrect password. Access denied.', 'danger')
        return redirect(url_for('dashboard'))

    req = BloodRequest.query.get_or_404(id)
    if req.user_id == session['user_id']:
        db.session.delete(req)
        db.session.commit()
        flash('Request permanently removed.', 'info')
    else:
        flash('Unauthorized: You can only delete your own requests.', 'danger')
    return redirect(url_for('dashboard'))

@app.route('/delete_donor', methods=['POST'])
def delete_donor():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    donor = Donor.query.filter_by(user_id=session['user_id']).first()
    if donor:
        db.session.delete(donor)
        db.session.commit()
        flash('Donor profile removed successfully.', 'info')
    return redirect(url_for('dashboard'))

@app.route('/donate', methods=['GET', 'POST'])
def donate():
    if 'user_id' not in session:
        flash('Please login to register as a donor', 'warning')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        weight = float(request.form['weight'])
        if weight < 50:
            flash('Weight must be at least 50kg to be eligible for donation.', 'danger')
            return redirect(url_for('donate'))

        # Check if donor profile already exists
        existing_donor = Donor.query.filter_by(user_id=session['user_id']).first()
        
        if existing_donor:
            existing_donor.blood_group = request.form['blood_group']
            existing_donor.phone = request.form['phone']
            existing_donor.city = request.form['city']
            existing_donor.address = request.form['address']
            existing_donor.dob = datetime.strptime(request.form['dob'], '%Y-%m-%d').date()
            existing_donor.gender = request.form['gender']
            existing_donor.weight = weight
            existing_donor.latitude = float(request.form['latitude']) if request.form.get('latitude') else None
            existing_donor.longitude = float(request.form['longitude']) if request.form.get('longitude') else None
            flash('Donor profile updated successfully!', 'success')
        else:
            new_donor = Donor(
                user_id=session['user_id'],
                blood_group=request.form['blood_group'],
                phone=request.form['phone'],
                city=request.form['city'],
                address=request.form['address'],
                dob=datetime.strptime(request.form['dob'], '%Y-%m-%d').date(),
                gender=request.form['gender'],
                weight=weight,
                latitude=float(request.form['latitude']) if request.form.get('latitude') else None,
                longitude=float(request.form['longitude']) if request.form.get('longitude') else None
            )
            db.session.add(new_donor)
            flash('You are now registered as a donor!', 'success')
            
        db.session.commit()
        return redirect(url_for('donors'))
    
    # Pre-fill form if donor exists
    donor = None
    if 'user_id' in session:
        donor = Donor.query.filter_by(user_id=session['user_id']).first()
        
    return render_template('donate.html', donor=donor)

@app.route('/eligibility', methods=['GET', 'POST'])
def eligibility():
    if request.method == 'POST':
        # Backend verify (optional but good for session setting)
        session['eligible'] = True
        return {"status": "success", "message": "Eligibility confirmed"}
    return render_template('eligibility.html')

@app.route('/donors')
def donors():
    query = db.session.query(
        User.fullname, 
        User.email, 
        Donor.blood_group, 
        Donor.city, 
        Donor.address, 
        Donor.phone, 
        Donor.latitude, 
        Donor.longitude
    ).join(Donor, User.id == Donor.user_id)
    
    # Filtering
    blood_filter = request.args.get('blood_group')
    city_filter = request.args.get('city')
    
    if blood_filter:
        query = query.filter(Donor.blood_group == blood_filter)
    if city_filter:
        query = query.filter(Donor.city.ilike(f'%{city_filter}%'))
        
    donors_list = query.all()
    return render_template('donor_list.html', donors=donors_list)

@app.route('/match_donors/<int:request_id>')
def match_donors(request_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    blood_request = BloodRequest.query.get_or_404(request_id)
    target_group = blood_request.blood_group
    
    # Get compatible blood groups
    compatible_groups = BLOOD_COMPATIBILITY.get(target_group, [target_group])
    
    # Query eligible donors with compatible blood types
    query = db.session.query(User, Donor).join(Donor, User.id == Donor.user_id)\
        .filter(Donor.blood_group.in_(compatible_groups))
        
    # In a real app, we would rank by distance here if lat/lng are available
    donors = query.all()
    
    # Filter by eligibility (custom logic since it's a @property)
    eligible_donors = [d for d in donors if d.Donor.is_eligible]
    
    return render_template('donor_matches.html', 
                         request=blood_request, 
                         donors=eligible_donors,
                         compatible_groups=compatible_groups)

import qrcode
import socket

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

@app.route('/generate_qr')
def generate_qr():
    url = request.args.get('url')
    if not url:
        return "No URL provided", 400
    img = qrcode.make(url)
    img_path = os.path.join('static', 'images', 'site_qr.png')
    img.save(img_path)
    return redirect(url_for('static', filename='images/site_qr.png'))

@app.route('/scan')
def scan():
    ip = get_local_ip()
    site_url = f"http://{ip}:5000"
    # Generate QR code image
    img = qrcode.make(site_url)
    os.makedirs(os.path.join('static', 'images'), exist_ok=True)
    img_path = os.path.join('static', 'images', 'site_qr.png')
    img.save(img_path)
    return render_template('scan.html', site_url=site_url, qr_img=url_for('static', filename='images/site_qr.png'))

@app.route('/request', methods=['GET', 'POST'])
def request_blood():
    if 'user_id' not in session:
        flash('Please login to request blood', 'warning')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        try:
            # Log the incoming form data (excluding sensitive fields)
            print(f"--- POST /request ---")
            print(f"Form Data: { {k: v for k, v in request.form.items() if 'password' not in k} }")
            
            lat = request.form.get('latitude')
            lng = request.form.get('longitude')
            
            # Form validation
            if not request.form.get('urgency'):
                flash('Please select an urgency level', 'danger')
                return redirect(url_for('request_blood'))

            new_request = BloodRequest(
                user_id=session['user_id'],
                patient_name=request.form['patient_name'],
                blood_group=request.form['blood_group'],
                units=int(request.form['units']) if request.form.get('units') else 1,
                urgency=request.form['urgency'],
                hospital=request.form['hospital'],
                contact_person=request.form['contact_person'],
                contact_number=request.form['contact_number'],
                date_needed=datetime.strptime(request.form['date_needed'], '%Y-%m-%d').date(),
                latitude=float(lat) if lat and lat.strip() else None,
                longitude=float(lng) if lng and lng.strip() else None,
                is_emergency=True if request.form.get('is_emergency') == 'on' else False
            )
            db.session.add(new_request)
            db.session.commit()
            print("Successfully saved request to database")
            flash('Blood request posted successfully!', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            import traceback
            err_msg = traceback.format_exc()
            print(f"ERROR in request_blood:\n{err_msg}")
            with open('error_log.txt', 'a') as f:
                f.write(f"\n--- Error at {datetime.now()} ---\n{err_msg}\n")
            flash(f'An error occurred: {str(e)}', 'danger')
            return redirect(url_for('request_blood'))
        
    my_requests = BloodRequest.query.filter_by(user_id=session['user_id']).all()
    return render_template('request.html', my_requests=my_requests)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
