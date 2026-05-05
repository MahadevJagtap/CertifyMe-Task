"""
CertifyMe - Flask Application
Main application file with authentication and opportunity management routes.
"""

import os
import re
import logging
from datetime import datetime, timedelta

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, jsonify, abort
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from werkzeug.security import generate_password_hash

from models import db, Admin, Opportunity

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'certifyme-dev-secret-key-change-in-prod')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///certifyme.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Serializer for password reset tokens
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('CertifyMe')


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


# ---------------------------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------------------------

def is_valid_email(email):
    """Validate email format using regex."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def generate_reset_token(email):
    """Generate a timed token for password reset."""
    return serializer.dumps(email, salt='password-reset-salt')


def verify_reset_token(token, max_age=3600):
    """Verify a password reset token. Valid for 1 hour (3600 seconds)."""
    try:
        email = serializer.loads(token, salt='password-reset-salt', max_age=max_age)
        return email
    except SignatureExpired:
        return None
    except BadSignature:
        return None


# ---------------------------------------------------------------------------
# Authentication Routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """Root route - redirect to dashboard if logged in, else to login."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Handle user registration."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validation
        errors = []

        if not full_name:
            errors.append('Full name is required.')
        if not email:
            errors.append('Email is required.')
        elif not is_valid_email(email):
            errors.append('Please enter a valid email address.')
        if not password:
            errors.append('Password is required.')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters long.')
        if password != confirm_password:
            errors.append('Passwords do not match.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('signup.html', full_name=full_name, email=email)

        # Check if email already exists
        existing_admin = Admin.query.filter_by(email=email).first()
        if existing_admin:
            flash('An account with this email already exists.', 'danger')
            return render_template('signup.html', full_name=full_name, email=email)

        # Create new admin
        new_admin = Admin(full_name=full_name, email=email)
        new_admin.set_password(password)
        db.session.add(new_admin)
        db.session.commit()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        if not email or not password:
            flash('Please fill in all fields.', 'danger')
            return render_template('login.html', email=email)

        admin = Admin.query.filter_by(email=email).first()

        if admin is None or not admin.check_password(password):
            flash('Invalid email or password.', 'danger')
            return render_template('login.html', email=email)

        login_user(admin, remember=remember)
        logger.info(f'Admin {admin.email} logged in successfully.')

        next_page = request.args.get('next')
        return redirect(next_page or url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Handle forgot password - generate reset link."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()

        if not email:
            flash('Please enter your email address.', 'danger')
            return render_template('forgot_password.html')

        # Always show the same message to protect privacy
        flash('If an account with that email exists, a password reset link has been sent.', 'success')

        admin = Admin.query.filter_by(email=email).first()
        if admin:
            token = generate_reset_token(admin.email)
            reset_url = url_for('reset_password', token=token, _external=True)
            logger.info(f'[PASSWORD RESET LINK] For {admin.email}: {reset_url}')

        return render_template('forgot_password.html')

    return render_template('forgot_password.html')


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Handle password reset with token."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    email = verify_reset_token(token)
    if email is None:
        flash('The password reset link is invalid or has expired. Please request a new one.', 'danger')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        errors = []
        if not password:
            errors.append('Password is required.')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters long.')
        if password != confirm_password:
            errors.append('Passwords do not match.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('reset_password.html', token=token)

        admin = Admin.query.filter_by(email=email).first()
        if admin:
            admin.set_password(password)
            db.session.commit()
            flash('Your password has been reset successfully! Please log in.', 'success')
            logger.info(f'Password reset completed for {admin.email}.')
            return redirect(url_for('login'))
        else:
            flash('Account not found.', 'danger')
            return redirect(url_for('forgot_password'))

    return render_template('reset_password.html', token=token)


# ---------------------------------------------------------------------------
# Dashboard Route
# ---------------------------------------------------------------------------

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard page showing all opportunities for the logged-in admin."""
    opportunities = Opportunity.query.filter_by(admin_id=current_user.id)\
        .order_by(Opportunity.created_at.desc()).all()
    return render_template('dashboard.html', opportunities=opportunities, admin=current_user)


# ---------------------------------------------------------------------------
# Opportunity API Routes
# ---------------------------------------------------------------------------

@app.route('/api/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    """Fetch all opportunities for the currently logged-in admin."""
    opportunities = Opportunity.query.filter_by(admin_id=current_user.id)\
        .order_by(Opportunity.created_at.desc()).all()
    return jsonify({
        'success': True,
        'opportunities': [opp.to_dict() for opp in opportunities],
        'count': len(opportunities)
    })


@app.route('/api/opportunities', methods=['POST'])
@login_required
def create_opportunity():
    """Create a new opportunity for the logged-in admin."""
    data = request.form if request.form else request.get_json()

    if not data:
        return jsonify({'success': False, 'message': 'No data provided.'}), 400

    # Extract and validate required fields
    name = (data.get('name') or '').strip()
    category = (data.get('category') or '').strip()
    duration = (data.get('duration') or '').strip()
    start_date = (data.get('start_date') or '').strip()
    description = (data.get('description') or '').strip()
    skills = (data.get('skills') or '').strip()
    future_opportunities = (data.get('future_opportunities') or '').strip()
    max_applicants_raw = data.get('max_applicants')

    errors = []
    if not name:
        errors.append('Opportunity name is required.')
    if not category:
        errors.append('Category is required.')
    if not duration:
        errors.append('Duration is required.')
    if not start_date:
        errors.append('Start date is required.')
    if not description:
        errors.append('Description is required.')

    max_applicants = None
    if max_applicants_raw:
        try:
            max_applicants = int(max_applicants_raw)
            if max_applicants < 1:
                errors.append('Max applicants must be at least 1.')
        except (ValueError, TypeError):
            errors.append('Max applicants must be a valid number.')

    if errors:
        return jsonify({'success': False, 'message': ' '.join(errors)}), 400

    opportunity = Opportunity(
        admin_id=current_user.id,
        name=name,
        category=category,
        duration=duration,
        start_date=start_date,
        description=description,
        skills=skills,
        future_opportunities=future_opportunities,
        max_applicants=max_applicants
    )
    db.session.add(opportunity)
    db.session.commit()

    logger.info(f'Opportunity "{name}" created by admin {current_user.email}.')

    return jsonify({
        'success': True,
        'message': 'Opportunity created successfully!',
        'opportunity': opportunity.to_dict()
    }), 201


@app.route('/api/opportunities/<int:opp_id>', methods=['GET'])
@login_required
def get_opportunity(opp_id):
    """Fetch a single opportunity by ID (ownership enforced)."""
    opportunity = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()

    if not opportunity:
        return jsonify({'success': False, 'message': 'Opportunity not found.'}), 404

    return jsonify({
        'success': True,
        'opportunity': opportunity.to_dict()
    })


@app.route('/api/opportunities/<int:opp_id>', methods=['PUT'])
@login_required
def update_opportunity(opp_id):
    """Update an existing opportunity (ownership enforced)."""
    opportunity = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()

    if not opportunity:
        return jsonify({'success': False, 'message': 'Opportunity not found.'}), 404

    data = request.form if request.form else request.get_json()

    if not data:
        return jsonify({'success': False, 'message': 'No data provided.'}), 400

    # Extract and validate
    name = (data.get('name') or '').strip()
    category = (data.get('category') or '').strip()
    duration = (data.get('duration') or '').strip()
    start_date = (data.get('start_date') or '').strip()
    description = (data.get('description') or '').strip()
    skills = (data.get('skills') or '').strip()
    future_opportunities = (data.get('future_opportunities') or '').strip()
    max_applicants_raw = data.get('max_applicants')

    errors = []
    if not name:
        errors.append('Opportunity name is required.')
    if not category:
        errors.append('Category is required.')
    if not duration:
        errors.append('Duration is required.')
    if not start_date:
        errors.append('Start date is required.')
    if not description:
        errors.append('Description is required.')

    max_applicants = None
    if max_applicants_raw:
        try:
            max_applicants = int(max_applicants_raw)
            if max_applicants < 1:
                errors.append('Max applicants must be at least 1.')
        except (ValueError, TypeError):
            errors.append('Max applicants must be a valid number.')

    if errors:
        return jsonify({'success': False, 'message': ' '.join(errors)}), 400

    # Update fields
    opportunity.name = name
    opportunity.category = category
    opportunity.duration = duration
    opportunity.start_date = start_date
    opportunity.description = description
    opportunity.skills = skills
    opportunity.future_opportunities = future_opportunities
    opportunity.max_applicants = max_applicants

    db.session.commit()

    logger.info(f'Opportunity "{name}" (ID: {opp_id}) updated by admin {current_user.email}.')

    return jsonify({
        'success': True,
        'message': 'Opportunity updated successfully!',
        'opportunity': opportunity.to_dict()
    })


@app.route('/api/opportunities/<int:opp_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opp_id):
    """Delete an opportunity (ownership enforced)."""
    opportunity = Opportunity.query.filter_by(id=opp_id, admin_id=current_user.id).first()

    if not opportunity:
        return jsonify({'success': False, 'message': 'Opportunity not found.'}), 404

    opp_name = opportunity.name
    db.session.delete(opportunity)
    db.session.commit()

    logger.info(f'Opportunity "{opp_name}" (ID: {opp_id}) deleted by admin {current_user.email}.')

    return jsonify({
        'success': True,
        'message': 'Opportunity deleted successfully!'
    })


# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'message': 'Resource not found.'}), 404
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'message': 'Internal server error.'}), 500
    return render_template('500.html'), 500


# ---------------------------------------------------------------------------
# Database Initialization & App Entry Point
# ---------------------------------------------------------------------------

with app.app_context():
    db.create_all()
    logger.info('Database tables created successfully.')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
