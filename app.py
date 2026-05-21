from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
import re
import datetime
import time
import secrets
from bson import ObjectId
from config import Config
from database import (
    db_instance,
    get_users_collection,
    get_ngos_collection,
    get_donations_collection,
    get_expenditures_collection,
)

# Initialize Flask app
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Connect to MongoDB when app starts
@app.before_request
def before_request():
    # Only attempt to connect if the database instance isn't already available
    if db_instance.db is None:
        db_instance.connect()

# Authorization helpers
def login_required(role=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if 'user' not in session:
                flash('Please login to continue.', 'warning')
                return redirect(url_for('login'))
            if role and session['user']['role'] != role:
                flash('Access denied.', 'danger')
                return redirect(url_for('index'))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

# File upload helper
def allowed_file(file):
    if not file or not getattr(file, 'filename', None):
        return False

    filename = file.filename
    if '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()
    if extension not in app.config['ALLOWED_EXTENSIONS']:
        return False

    allowed_mimetypes = {
        'application/pdf',
        'image/jpeg',
        'image/png',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }

    mimetype = getattr(file, 'mimetype', '')
    if mimetype and mimetype.lower() in allowed_mimetypes:
        return True

    # Fall back to extension-based check when mimetype is not available
    return extension in app.config['ALLOWED_EXTENSIONS']

def normalize_status(status):
    return str(status).strip().lower()

def is_completed_status(status):
    return normalize_status(status) == 'completed'


def clean_amount(value):
    if not value:
        return 0.0

    value = str(value)
    value = value.replace('₹', '')
    value = value.replace(',', '')
    value = value.replace('SepoliaETH', '')
    value = value.strip()

    try:
        return float(value)
    except Exception:
        return 0.0


def is_crypto_payment(payment_method, currency=''):
    payment_method = normalize_status(payment_method)
    currency = normalize_status(currency)
    return ('eth' in payment_method or 'ethereum' in payment_method or
            'eth' in currency or 'sepoliaeth' in currency)


def calculate_wallet_balance(ngo_id):
    fiat_received = 0.0
    crypto_received = 0.0

    ngo_id_filter = ngo_id
    if ObjectId.is_valid(str(ngo_id)):
        ngo_id_filter = {'$in': [ngo_id, ObjectId(str(ngo_id))]}

    donations = get_donations_collection().find({'ngo_id': ngo_id_filter})

    for donation in donations:
        if not is_completed_status(donation.get('status', '')):
            continue

        amount = clean_amount(donation.get('amount'))
        if is_crypto_payment(donation.get('payment_method', ''), donation.get('currency', '')):
            crypto_received += amount
        else:
            fiat_received += amount

    expense_total = 0.0
    for expense in get_expenditures_collection().find({'ngo_id': ngo_id_filter}):
        expense_total += clean_amount(expense.get('amount'))

    fiat_balance = fiat_received - expense_total

    return {
        'fiat_balance': round(fiat_balance, 2),
        'crypto_balance': round(crypto_received, 4),
        'expense_total': round(expense_total, 2),
        'fiat_received': round(fiat_received, 2),
        'crypto_received': round(crypto_received, 4),
    }


def is_valid_optional_wallet(wallet_address):
    if not wallet_address:
        return True
    return is_valid_wallet(wallet_address)

def is_valid_wallet(wallet_address):
    return bool(re.fullmatch(r'0x[a-fA-F0-9]{40}', wallet_address or ''))

def build_fiat_order_id():
    return f"order_{int(time.time())}_{secrets.token_hex(4)}"

def build_fiat_payment_id():
    return f"pay_{int(time.time())}_{secrets.token_hex(5)}"

# ==================== SITE ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('index'))
    role = session['user']['role']
    if role == 'donor':
        return redirect(url_for('donor_dashboard'))
    if role == 'ngo':
        return redirect(url_for('ngo_dashboard'))
    if role == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('index'))

@app.route('/profile')
@login_required()
def profile():
    user = session['user']
    return render_template('profile.html', user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        if role == 'ngo':
            collection = get_ngos_collection()
            user = collection.find_one({'email': email})
        else:
            collection = get_users_collection()
            user = collection.find_one({'email': email, 'role': role})

        if user and check_password_hash(user['password'], password):
            session['user'] = {
                'id': str(user['_id']),
                'name': user.get('name') or user.get('ngo_name'),
                'email': user['email'],
                'role': role,
            }
            flash(f'Welcome back, {session["user"]["name"]}!', 'success')
            return redirect(url_for('dashboard'))

        flash('Invalid credentials. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = 'donor'

        users_collection = get_users_collection()
        if users_collection.find_one({'email': email}):
            flash('Email already exists.', 'warning')
            return redirect(url_for('register'))

        wallet_address = request.form.get('wallet_address', '').strip()
        if not is_valid_optional_wallet(wallet_address):
            flash('Please enter a valid Ethereum wallet address or leave it blank.', 'warning')
            return redirect(url_for('register'))

        user = {
            'name': name,
            'email': email,
            'password': generate_password_hash(password),
            'role': role,
            'wallet_address': wallet_address,
            'created_at': datetime.datetime.utcnow(),
        }
        users_collection.insert_one(user)
        flash('Donor account created. Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/register-ngo', methods=['GET', 'POST'])
def register_ngo():
    if request.method == 'POST':
        ngo_name = request.form.get('ngo_name')
        email = request.form.get('email')
        password = request.form.get('password')

        ngos_collection = get_ngos_collection()
        if ngos_collection.find_one({'email': email}):
            flash('Email already exists.', 'warning')
            return redirect(url_for('register_ngo'))

        wallet_address = request.form.get('wallet_address', '').strip()
        if not is_valid_optional_wallet(wallet_address):
            flash('Please enter a valid Ethereum wallet address or leave it blank.', 'warning')
            return redirect(url_for('register_ngo'))

        ngo = {
            'ngo_name': ngo_name,
            'email': email,
            'password': generate_password_hash(password),
            'description': request.form.get('description', ''),
            'wallet_address': wallet_address,
            'verified': False,
            'created_at': datetime.datetime.utcnow(),
        }
        ngos_collection.insert_one(ngo)
        flash('NGO account created. Please login now.', 'success')
        return redirect(url_for('login'))

    return render_template('register_ngo.html')

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.pop('user', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ==================== DONOR MODULE ====================

@app.route('/donor/dashboard')
@login_required(role='donor')
def donor_dashboard():
    try:
        ngos = list(get_ngos_collection().find({'verified': True}))
        donations = list(get_donations_collection().find({'donor_id': session['user']['email']}))

        # Process NGOs
        for ngo in ngos:
            ngo['_id'] = str(ngo['_id'])
        
        # Process donations
        for donation in donations:
            donation['_id'] = str(donation['_id'])
            # Ensure created_at is datetime object for formatting
            if 'created_at' in donation and donation['created_at']:
                if hasattr(donation['created_at'], 'strftime'):
                    pass  # Already datetime
                else:
                    donation['created_at'] = datetime.datetime.now()  # Fallback
            
            # Fetch all linked expenditure proofs for transparency
            exps = list(get_expenditures_collection().find({'donation_id': str(donation['_id'])}))
            if exps:
                for e in exps: e['_id'] = str(e['_id'])
                donation['proofs'] = exps
                # Aggregate utilization across all proofs
                total_spent = sum(e.get('amount_spent', 0) for e in exps)
                donation['utilization_pct'] = round((total_spent / float(donation.get('amount', 0))) * 100, 1) if float(donation.get('amount', 0)) > 0 else 0
                # For backward compatibility with single-file templates
                donation['proof'] = exps[0]
        
        # Calculate statistics
        total_donations = len(donations)
        total_amount = sum(float(donation.get('amount', 0)) for donation in donations)
        
        # Chart data
        donor_chart_labels = []
        donor_chart_values = []
        for donation in donations:
            if 'created_at' in donation and donation['created_at']:
                donor_chart_labels.append(donation['created_at'].strftime('%Y-%m-%d'))
                donor_chart_values.append(float(donation.get('amount', 0)))

        return render_template(
            'donor_dashboard.html',
            ngos=ngos,
            donations=donations,
            donor_chart_labels=donor_chart_labels,
            donor_chart_values=donor_chart_values,
            total_donations=total_donations,
            total_amount=total_amount,
            saved_ngos=[],  # TODO: Implement saved NGOs functionality
            recent_donations=donations[:5] if donations else [],
        )
    except Exception as e:
        flash('Error loading dashboard data.', 'error')
        # Return with empty data to prevent template errors
        return render_template(
            'donor_dashboard.html',
            ngos=[],
            donations=[],
            donor_chart_labels=[],
            donor_chart_values=[],
            total_donations=0,
            total_amount=0,
            saved_ngos=[],
            recent_donations=[],
        )

@app.route('/donor/donate', methods=['POST'])
@login_required(role='donor')
def donor_donate():
    ngo_id = request.form.get('ngo_id')
    amount = request.form.get('amount')
    payment_method = request.form.get('payment_method')
    transaction_hash = request.form.get('transaction_hash', '')

    try:
        amount_value = float(amount)
        if amount_value <= 0:
            raise ValueError
    except (TypeError, ValueError):
        flash('Please enter a valid donation amount.', 'warning')
        return redirect(url_for('donor_dashboard'))

    ngo = get_ngos_collection().find_one({'_id': ObjectId(ngo_id)})
    if not ngo:
        flash('Selected NGO does not exist.', 'danger')
        return redirect(url_for('donor_dashboard'))

    if payment_method == 'Ethereum':
        if not is_valid_wallet(ngo.get('wallet_address', '')):
            flash('Selected NGO does not have a valid Ethereum wallet address.', 'danger')
            return redirect(url_for('donor_dashboard'))
        if not transaction_hash:
            flash('Ethereum donation was not recorded because no transaction hash was received from MetaMask.', 'warning')
            return redirect(url_for('donor_dashboard'))

    donation = {
        'donor_id': session['user']['email'],
        'donor_name': session['user']['name'],
        'ngo_id': ngo_id,
        'ngo_name': ngo['ngo_name'],
        'amount': float(amount_value),
        'currency': 'SepoliaETH' if payment_method == 'Ethereum' else 'INR',
        'payment_method': payment_method,
        'transaction_hash': transaction_hash,
        'status': 'Completed' if transaction_hash else 'Pending',
        'created_at': datetime.datetime.utcnow(),
    }
    get_donations_collection().insert_one(donation)
    flash('Donation recorded successfully.', 'success')
    return redirect(url_for('donor_dashboard'))

@app.route('/donor/create-fiat-order', methods=['POST'])
@login_required(role='donor')
def donor_create_fiat_order():
    data = request.get_json(silent=True) or {}
    ngo_id = data.get('ngo_id', '').strip()
    amount = data.get('amount')

    try:
        amount_value = float(amount)
        if amount_value <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({'ok': False, 'message': 'Please enter a valid donation amount.'}), 400

    ngo = get_ngos_collection().find_one({'_id': ObjectId(ngo_id)}) if ObjectId.is_valid(ngo_id) else None
    if not ngo:
        return jsonify({'ok': False, 'message': 'Selected NGO does not exist.'}), 404

    order_id = build_fiat_order_id()
    session['pending_fiat_order'] = {
        'order_id': order_id,
        'ngo_id': ngo_id,
        'ngo_name': ngo['ngo_name'],
        'amount': amount_value,
        'payment_method': 'UPI/Card',
        'created_at': datetime.datetime.utcnow().isoformat(),
    }

    return jsonify({
        'ok': True,
        'order_id': order_id,
        'amount': amount_value,
        'amount_paise': int(round(amount_value * 100)),
        'currency': 'INR',
        'gateway': 'Razorpay',
        'ngo_name': ngo['ngo_name'],
        'checkout_options': ['UPI', 'Cards', 'Netbanking', 'Wallets'],
    })

@app.route('/donor/verify-fiat-payment', methods=['POST'])
@login_required(role='donor')
def donor_verify_fiat_payment():
    data = request.get_json(silent=True) or {}
    pending_order = session.get('pending_fiat_order')

    if not pending_order:
        return jsonify({'ok': False, 'message': 'No pending fiat order found. Please start payment again.'}), 400

    order_id = data.get('order_id', '').strip()
    selected_method = data.get('checkout_method', 'UPI')
    if order_id != pending_order.get('order_id'):
        return jsonify({'ok': False, 'message': 'Order verification failed. Please retry payment.'}), 400

    payment_id = build_fiat_payment_id()
    transaction_id = f"txn_{secrets.token_hex(6)}"
    donation = {
        'donor_id': session['user']['email'],
        'donor_name': session['user']['name'],
        'ngo_id': pending_order['ngo_id'],
        'ngo_name': pending_order['ngo_name'],
        'amount': float(pending_order['amount']),
        'currency': 'INR',
        'payment_method': pending_order['payment_method'],
        'transaction_hash': '',
        'gateway_order_id': pending_order['order_id'],
        'gateway_payment_id': payment_id,
        'gateway_transaction_id': transaction_id,
        'gateway_provider': 'Razorpay (Demo)',
        'gateway_checkout_method': selected_method,
        'status': 'Completed',
        'created_at': datetime.datetime.utcnow(),
    }
    get_donations_collection().insert_one(donation)
    session.pop('pending_fiat_order', None)
    flash(f'Fiat donation completed successfully. Transaction ID: {transaction_id}', 'success')

    return jsonify({
        'ok': True,
        'message': 'Payment verified successfully.',
        'payment_id': payment_id,
        'transaction_id': transaction_id,
        'redirect_url': url_for('donor_dashboard'),
    })

# ==================== DONOR ADDITIONAL ROUTES ====================

@app.route('/donor/donations')
@login_required(role='donor')
def donor_my_donations():
    donations = list(get_donations_collection().find({'donor_id': session['user']['email']}))
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        if 'created_at' in donation and donation['created_at']:
            donation['created_at'] = donation['created_at'].isoformat()
        
        # Fetch all linked proofs for each donation
        exps = list(get_expenditures_collection().find({'donation_id': str(donation['_id'])}))
        donation['utilization_pct'] = 0
        if exps:
            donation['proofs'] = exps
            total_spent = sum(e.get('amount_spent', 0) for e in exps)
            donation['utilization_pct'] = round((total_spent / float(donation.get('amount', 0))) * 100, 1) if float(donation.get('amount', 0)) > 0 else 0
    
    return render_template('donor_donations.html', donations=donations)

@app.route('/donor/receipts')
@login_required(role='donor')
def donor_receipts():
    donations = list(get_donations_collection().find({'donor_id': session['user']['email']}))
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        if 'created_at' in donation and donation['created_at']:
            donation['created_at'] = donation['created_at'].isoformat()
            
        # Link all receipt details for the receipts page
        exps = list(get_expenditures_collection().find({'donation_id': str(donation['_id'])}))
        donation['utilization_pct'] = 0
        donation['total_spent'] = 0
        if exps:
            donation['proofs'] = exps
            total_spent = sum(e.get('amount_spent', 0) for e in exps)
            donation['total_spent'] = total_spent
            donation['utilization_pct'] = round((total_spent / float(donation.get('amount', 0))) * 100, 1) if float(donation.get('amount', 0)) > 0 else 0
    
    return render_template('donor_receipts.html', donations=donations)

@app.route('/donor/settings', endpoint='donor_settings', methods=['GET', 'POST'])
@login_required(role='donor')
def donor_settings():
    user = get_users_collection().find_one({'email': session['user']['email']})
    if not user:
        flash('Unable to load donor settings.', 'danger')
        return redirect(url_for('donor_dashboard'))

    if request.method == 'POST':
        updates = {}
        name = request.form.get('name')
        phone = request.form.get('phone')
        bio = request.form.get('bio')
        wallet_address = request.form.get('wallet_address')
        email_notifications = request.form.get('email_notifications')
        default_payment = request.form.get('default_payment')

        if name:
            updates['name'] = name
        if phone is not None:
            updates['phone'] = phone
        if bio is not None:
            updates['bio'] = bio
        if wallet_address is not None:
            updates['wallet_address'] = wallet_address
        if email_notifications is not None:
            updates['email_notifications'] = email_notifications
        if default_payment is not None:
            updates['default_payment'] = default_payment

        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        if current_password and new_password and confirm_password:
            if not check_password_hash(user['password'], current_password):
                flash('Current password is incorrect.', 'danger')
                return redirect(url_for('donor_settings'))
            if new_password != confirm_password:
                flash('New password and confirmation do not match.', 'warning')
                return redirect(url_for('donor_settings'))
            updates['password'] = generate_password_hash(new_password)

        if updates:
            get_users_collection().update_one({'_id': user['_id']}, {'$set': updates})
            if 'name' in updates:
                session['user']['name'] = updates['name']
            flash('Donor settings updated successfully.', 'success')
            user.update(updates)

    donations = list(get_donations_collection().find({'donor_id': session['user']['email']}))
    user['total_donations'] = len(donations)
    user['total_amount'] = sum(float(d.get('amount', 0)) for d in donations)
    
    return render_template('donor_settings_new.html', user=user)

@app.route('/donor/saved-ngos')
@login_required(role='donor')
def donor_saved_ngos():
    # Get NGOs that user has donated to
    user_donations = list(get_donations_collection().find({'donor_id': session['user']['email']}))
    donated_ngo_ids = set(d.get('ngo_id') for d in user_donations if d.get('ngo_id'))

    donation_totals = {}
    for donation in user_donations:
        ngo_id = str(donation.get('ngo_id'))
        if not ngo_id:
            continue
        try:
            amount = float(donation.get('amount', 0))
        except (TypeError, ValueError):
            amount = 0
        donation_totals[ngo_id] = donation_totals.get(ngo_id, 0) + amount
    
    ngos = list(get_ngos_collection().find({'_id': {'$in': [ObjectId(ngo_id) for ngo_id in donated_ngo_ids]}}))
    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
        ngo['total_donated'] = donation_totals.get(ngo['_id'], 0)
        if 'created_at' in ngo and ngo['created_at']:
            ngo['created_at'] = str(ngo['created_at'])

    total_saved_donated = sum(donation_totals.values())
    verified_count = sum(1 for ngo in ngos if ngo.get('verified'))
    impact_score = len(ngos) * 4
    return render_template(
        'donor_saved_ngos.html',
        ngos=ngos,
        total_saved_donated=total_saved_donated,
        verified_count=verified_count,
        impact_score=impact_score,
    )

@app.route('/donor/notifications')
@login_required(role='donor')
def donor_notifications():
    # Fetch recent donations to simulate activity notifications
    donations = list(get_donations_collection().find(
        {'donor_id': session['user']['email']}
    ).sort('created_at', -1).limit(10))
    
    notifications = []
    for d in donations:
        status_msg = "successfully processed" if d['status'] == 'completed' else "currently pending"
        notifications.append({
            'title': 'Donation Status Update',
            'message': f"Your donation of {d['amount']} { 'ETH' if d['payment_method'] == 'Ethereum' else 'INR' } to {d['ngo_name']} has been {status_msg}.",
            'time': d['created_at'].strftime('%b %d, %Y %H:%M'),
            'type': 'success' if d['status'] == 'completed' else 'warning'
        })
    
    return render_template('donor_notifications.html', notifications=notifications)


# ==================== NGO MODULE ====================

@app.route('/ngo/dashboard')
@login_required(role='ngo')
def ngo_dashboard():
    ngo = get_ngos_collection().find_one({'email': session['user']['email']})
    donations = list(get_donations_collection().find({'ngo_id': str(ngo['_id'])}))
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        donation['status'] = normalize_status(donation.get('status', 'pending'))
        donation['amount'] = clean_amount(donation.get('amount', 0))
        if not donation.get('payment_method') and donation.get('currency'):
            if 'eth' in normalize_status(donation.get('currency', '')):
                donation['payment_method'] = 'Ethereum'

    expenditures = list(get_expenditures_collection().find({'ngo_id': str(ngo['_id'])}))
    for expense in expenditures:
        expense['_id'] = str(expense['_id'])

    balance = calculate_wallet_balance(str(ngo['_id']))
    expense_labels = [expense['created_at'].strftime('%Y-%m-%d') for expense in expenditures]
    expense_values = [expense['amount_spent'] for expense in expenditures]

    return render_template(
        'ngo_dashboard.html',
        ngo=ngo,
        donations=donations,
        expenditures=expenditures,
        expense_labels=expense_labels,
        expense_values=expense_values,
        fiat_balance=balance.get('fiat_balance', 0),
        crypto_balance=balance.get('crypto_balance', 0),
        expense_total=balance.get('expense_total', 0),
        fiat_received=balance.get('fiat_received', 0),
        crypto_received=balance.get('crypto_received', 0),
    )

@app.route('/ngo/upload-proof', methods=['POST'])
@login_required(role='ngo')
def ngo_upload_proof():
    ngo = get_ngos_collection().find_one({'email': session['user']['email']})
    donation_id = request.form.get('donation_id')
    amount_spent = request.form.get('amount_spent')
    purpose = request.form.get('purpose')
    
    # Handle multiple files from the 'bill_files' input field
    files = request.files.getlist('bill_files') or []
    if not files or files == [None]:
        single_file = request.files.get('bill_file')
        if single_file:
            files = [single_file]

    if not donation_id or not purpose or not amount_spent:
        flash('All fields are required.', 'warning')
        return redirect(url_for('ngo_dashboard'))

    donation = None
    if ObjectId.is_valid(donation_id):
        donation = get_donations_collection().find_one({'_id': ObjectId(donation_id)})
    if not donation:
        flash('Please select a valid donation from the dropdown.', 'warning')
        return redirect(url_for('ngo_dashboard'))

    donation_id = str(donation['_id'])
    donor_id = donation.get('donor_id')
    donor_name = donation.get('donor_name')

    filenames = []
    for file in files:
        if file and allowed_file(file):
            filename = f"{session['user']['email']}_{int(time.time())}_{file.filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            filenames.append(filename)

    if not filenames:
        flash('Please upload at least one valid file (pdf, jpg, png, doc, docx).', 'warning')
        return redirect(url_for('ngo_dashboard'))

    expenditure = {
        'donation_id': donation_id,
        'donor_id': donor_id,
        'donor_name': donor_name,
        'ngo_id': str(ngo['_id']),
        'ngo_name': ngo['ngo_name'],
        'purpose': purpose,
        'amount_spent': float(amount_spent),
        'bill_files': filenames, # Now stores a list of files
        'created_at': datetime.datetime.utcnow(),
    }
    get_expenditures_collection().insert_one(expenditure)
    flash(f'Proof uploaded successfully with {len(filenames)} file(s).', 'success')
    return redirect(url_for('ngo_dashboard'))

@app.route('/ngo/update-wallet', methods=['POST'])
@login_required(role='ngo')
def ngo_update_wallet():
    wallet_address = request.form.get('wallet_address', '').strip()
    if not is_valid_wallet(wallet_address):
        flash('Please enter a valid wallet address.', 'warning')
        return redirect(url_for('ngo_dashboard'))

    ngo = get_ngos_collection().find_one({'email': session['user']['email']})
    if ngo:
        get_ngos_collection().update_one(
            {'_id': ngo['_id']},
            {'$set': {'wallet_address': wallet_address}}
        )
        flash('Wallet address updated successfully.', 'success')
    else:
        flash('NGO account not found.', 'danger')

    return redirect(url_for('ngo_dashboard'))

# ==================== ADMIN MODULE ====================

@app.route('/admin/dashboard')
@login_required(role='admin')
def admin_dashboard():
    ngos = list(get_ngos_collection().find())
    users = list(get_users_collection().find())
    donations = list(get_donations_collection().find())

    ngo_totals = {}
    for donation in donations:
        ngo_totals[donation['ngo_name']] = ngo_totals.get(donation['ngo_name'], 0) + donation['amount']

    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
    for user in users:
        user['_id'] = str(user['_id'])
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        
        # Link all proofs for admin verification
        exps = list(get_expenditures_collection().find({'donation_id': str(donation['_id'])}))
        if exps:
            donation['proofs'] = exps

    admin_chart_labels = list(ngo_totals.keys())
    admin_chart_values = list(ngo_totals.values())

    return render_template(
        'admin_dashboard.html',
        ngos=ngos,
        users=users,
        donations=donations,
        admin_chart_labels=admin_chart_labels,
        admin_chart_values=admin_chart_values,
    )

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/admin/verify-ngo/<ngo_id>', methods=['POST'])
@login_required(role='admin')
def admin_verify_ngo(ngo_id):
    get_ngos_collection().update_one({'_id': ObjectId(ngo_id)}, {'$set': {'verified': True}})
    flash('NGO verified successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/remove-user/<user_id>', methods=['POST'])
@login_required(role='admin')
def admin_remove_user(user_id):
    get_users_collection().delete_one({'_id': ObjectId(user_id)})
    flash('User removed successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/update-ngo-wallet/<ngo_id>', methods=['POST'])
@login_required(role='admin')
def admin_update_ngo_wallet(ngo_id):
    wallet_address = request.form.get('wallet_address', '').strip()
    if not is_valid_wallet(wallet_address):
        flash('Please enter a valid wallet address.', 'warning')
        return redirect(url_for('admin_dashboard'))

    try:
        get_ngos_collection().update_one(
            {'_id': ObjectId(ngo_id)},
            {'$set': {'wallet_address': wallet_address}}
        )
        flash('NGO wallet address updated successfully.', 'success')
    except Exception as e:
        flash(f'Error updating wallet: {str(e)}', 'danger')

    return redirect(url_for('admin_dashboard'))

# ==================== ADMIN SECTIONS ====================

@app.route('/admin/users')
@login_required(role='admin')
def admin_users():
    users = list(get_users_collection().find())
    for user in users:
        user['_id'] = str(user['_id'])
    
    return render_template('admin_users.html', users=users)

@app.route('/admin/ngos')
@login_required(role='admin')
def admin_ngos():
    ngos = list(get_ngos_collection().find())
    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
    
    return render_template('admin_ngos.html', ngos=ngos)

@app.route('/admin/donations')
@login_required(role='admin')
def admin_donations():
    donations = list(get_donations_collection().find())
    for donation in donations:
        donation['_id'] = str(donation['_id'])
    
    return render_template('admin_donations.html', donations=donations)

@app.route('/admin/verification')
@login_required(role='admin')
def admin_verification():
    ngos = list(get_ngos_collection().find({'verified': False}))
    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
    
    return render_template('admin_verification.html', ngos=ngos)

@app.route('/admin/analytics')
@login_required(role='admin')
def admin_analytics():
    donations = list(get_donations_collection().find())
    ngos = list(get_ngos_collection().find())
    users = list(get_users_collection().find())
    
    # Convert ObjectIds to strings for JSON serialization
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        if 'created_at' in donation and donation['created_at']:
            donation['created_at'] = donation['created_at'].isoformat()
    
    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
        if 'created_at' in ngo and ngo['created_at']:
            ngo['created_at'] = ngo['created_at'].isoformat()
    
    for user in users:
        user['_id'] = str(user['_id'])
        if 'created_at' in user and user['created_at']:
            user['created_at'] = user['created_at'].isoformat()
    
    # Calculate statistics
    total_donations = sum(d['amount'] for d in donations)
    total_ethereum_donations = sum(d['amount'] for d in donations if d['payment_method'] == 'Ethereum')
    total_fiat_donations = sum(d['amount'] for d in donations if d['payment_method'] != 'Ethereum')
    
    # Monthly donation trends
    monthly_data = {}
    for donation in donations:
        if 'created_at' in donation and donation['created_at']:
            month = donation['created_at'][:7]  # Extract YYYY-MM from ISO format
            monthly_data[month] = monthly_data.get(month, 0) + donation['amount']
    
    # NGO performance
    ngo_performance = {}
    for ngo in ngos:
        ngo_donations = [d for d in donations if d['ngo_id'] == str(ngo['_id'])]
        ngo_performance[ngo['ngo_name']] = {
            'total_donations': len(ngo_donations),
            'total_amount': sum(d['amount'] for d in ngo_donations),
            'verified': ngo['verified']
        }
    
    return render_template('admin_analytics.html', 
                         total_donations=total_donations,
                         total_ethereum_donations=total_ethereum_donations,
                         total_fiat_donations=total_fiat_donations,
                         monthly_data=monthly_data,
                         ngo_performance=ngo_performance,
                         donations_count=len(donations),
                         ngos_count=len(ngos),
                         users_count=len(users))

@app.route('/admin/reports')
@login_required(role='admin')
def admin_reports():
    # Generate report data
    donations = list(get_donations_collection().find())
    ngos = list(get_ngos_collection().find())
    users = list(get_users_collection().find())
    expenditures = list(get_expenditures_collection().find())
    
    # Convert ObjectIds to strings for JSON serialization
    for donation in donations:
        donation['_id'] = str(donation['_id'])
        if 'created_at' in donation and donation['created_at']:
            donation['created_at'] = donation['created_at'].isoformat()
    
    for ngo in ngos:
        ngo['_id'] = str(ngo['_id'])
        if 'created_at' in ngo and ngo['created_at']:
            ngo['created_at'] = ngo['created_at'].isoformat()
    
    for user in users:
        user['_id'] = str(user['_id'])
        if 'created_at' in user and user['created_at']:
            user['created_at'] = user['created_at'].isoformat()
    
    for expenditure in expenditures:
        expenditure['_id'] = str(expenditure['_id'])
        if 'created_at' in expenditure and expenditure['created_at']:
            expenditure['created_at'] = expenditure['created_at'].isoformat()
    
    # Report statistics
    report_data = {
        'total_donations': len(donations),
        'total_amount': sum(d['amount'] for d in donations),
        'verified_ngos': len([n for n in ngos if n['verified']]),
        'pending_ngos': len([n for n in ngos if not n['verified']]),
        'total_users': len(users),
        'total_expenditures': len(expenditures),
        'total_spent': sum(e.get('amount_spent', 0) for e in expenditures)
    }
    
    # Handle export requests
    if request.method == 'POST' and request.form.get('export_type'):
        export_type = request.form.get('export_type')
        if export_type == 'summary':
            csv_content = 'Platform Summary Report\n'
            csv_content += 'Generated,' + str(datetime.datetime.now()) + '\n\n'
            csv_content += 'Metric,Value\n'
            csv_content += 'Total Donations,' + str(report_data['total_donations']) + '\n'
            csv_content += 'Total Amount Raised,' + str(report_data['total_amount']) + '\n'
            csv_content += 'Verified NGOs,' + str(report_data['verified_ngos']) + '\n'
            csv_content += 'Pending NGOs,' + str(report_data['pending_ngos']) + '\n'
            csv_content += 'Total Users,' + str(report_data['total_users']) + '\n'
            csv_content += 'Total Expenditures,' + str(report_data['total_expenditures']) + '\n'
            csv_content += 'Total Spent,' + str(report_data['total_spent']) + '\n'
            
            from flask import Response
            response = Response(csv_content, mimetype='text/csv')
            response.headers['Content-Disposition'] = 'attachment; filename=platform_summary_report.csv'
            return response
    
    return render_template('admin_reports_simple.html', 
                         report_data=report_data,
                         donations=donations,
                         ngos=ngos,
                         users=users,
                         expenditures=expenditures)

@app.route('/admin/settings')
@login_required(role='admin')
def admin_settings():
    # Get system settings (could be stored in a settings collection)
    settings = {
        'app_name': 'NGO Donation Tracker',
        'maintenance_mode': False,
        'allow_registrations': True,
        'min_donation_amount': 1.0,
        'max_file_size': 10  # MB
    }
    
    return render_template('admin_settings.html', settings=settings)

@app.route('/admin/settings', methods=['POST'])
@login_required(role='admin')
def admin_update_settings():
    # Update settings logic here
    flash('Settings updated successfully.', 'success')
    return redirect(url_for('admin_settings'))

@app.route('/admin/create-user', methods=['POST'])
@login_required(role='admin')
def admin_create_user():
    name = request.form.get('name')
    email = request.form.get('email')
    role = request.form.get('role')
    password = request.form.get('password')
    
    if not all([name, email, role, password]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('admin_users'))
    
    users_collection = get_users_collection()
    if users_collection.find_one({'email': email}):
        flash('Email already exists.', 'warning')
        return redirect(url_for('admin_users'))
    
    user = {
        'name': name,
        'email': email,
        'password': generate_password_hash(password),
        'role': role,
        'wallet_address': request.form.get('wallet_address', ''),
        'created_at': datetime.datetime.utcnow(),
    }
    users_collection.insert_one(user)
    flash('User created successfully.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/delete-user/<user_id>', methods=['POST'])
@login_required(role='admin')
def admin_delete_user(user_id):
    users_collection = get_users_collection()
    user = users_collection.find_one({'_id': ObjectId(user_id)})
    
    if user and user['role'] == 'admin':
        flash('Cannot delete admin users.', 'danger')
        return redirect(url_for('admin_users'))
    
    users_collection.delete_one({'_id': ObjectId(user_id)})
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/delete-ngo/<ngo_id>', methods=['POST'])
@login_required(role='admin')
def admin_delete_ngo(ngo_id):
    # Delete NGO and related donations/expenditures
    get_ngos_collection().delete_one({'_id': ObjectId(ngo_id)})
    get_donations_collection().delete_many({'ngo_id': ngo_id})
    get_expenditures_collection().delete_many({'ngo_id': ngo_id})
    flash('NGO and related data deleted successfully.', 'success')
    return redirect(url_for('admin_ngos'))

@app.route('/admin/delete-donation/<donation_id>', methods=['POST'])
@login_required(role='admin')
def admin_delete_donation(donation_id):
    # Also delete related expenditures
    get_expenditures_collection().delete_many({'donation_id': donation_id})
    get_donations_collection().delete_one({'_id': ObjectId(donation_id)})
    flash('Donation deleted successfully.', 'success')
    return redirect(url_for('admin_donations'))

# ==================== API ROUTES ====================

@app.route('/donor/expenditures/<donor_identifier>', methods=['GET'])
def get_donor_expenditures_api(donor_identifier):
    """API endpoint to fetch all expenditures linked to a specific donor's donations"""
    try:
        donations = list(get_donations_collection().find({'donor_id': donor_identifier}))
        results = []
        
        for donation in donations:
            exps = list(get_expenditures_collection().find({'donation_id': str(donation['_id'])}))
            all_files = []
            total_spent = 0
            for e in exps:
                total_spent += e.get('amount_spent', 0)
                # Consolidate files from all expenditure reports for this donation
                all_files.extend(e.get('bill_files', [e.get('bill_file')] if e.get('bill_file') else []))

            results.append({
                'donation_id': str(donation['_id']),
                'amount': donation.get('amount'),
                'currency': donation.get('currency'),
                'ngo_name': donation.get('ngo_name'),
                'amount_spent': total_spent,
                'bill_files': all_files,
                'status': donation.get('status'),
                'created_at': donation.get('created_at').isoformat() if donation.get('created_at') else None,
                'utilization_pct': round((total_spent / float(donation.get('amount', 0))) * 100, 1) if float(donation.get('amount', 0)) > 0 else 0
            })
            
        return jsonify(results), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/users', methods=['POST'])
def create_user_api():
    try:
        data = request.json
        users_collection = get_users_collection()
        user = {
            'name': data.get('name'),
            'email': data.get('email'),
            'password': generate_password_hash(data.get('password', '')),
            'role': data.get('role', 'donor'),
            'wallet_address': data.get('wallet_address', ''),
            'created_at': datetime.datetime.now(datetime.timezone.utc),
        }
        result = users_collection.insert_one(user)
        return jsonify({'success': True, 'user_id': str(result.inserted_id)}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/ngos', methods=['GET'])
def get_all_ngos_api():
    try:
        ngos_collection = get_ngos_collection()
        ngos = list(ngos_collection.find())
        for ngo in ngos:
            ngo['_id'] = str(ngo['_id'])
        return jsonify(ngos), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html', error=str(e)), 500

def ensure_admin_user():
    users_collection = get_users_collection()
    if not users_collection.find_one({'role': 'admin'}):
        users_collection.insert_one({
            'name': 'Admin',
            'email': 'admin@ngo.local',
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'wallet_address': '',
            'created_at': datetime.datetime.now(datetime.timezone.utc),
        })
        print('Created default admin account: admin@ngo.local / admin123')

if __name__ == '__main__':
    try:
        print("--- Starting NGO Donation Tracker ---")
        if db_instance.connect():
            ensure_admin_user()
        else:
            print('WARNING: MongoDB is unavailable at localhost:27017.')
            print('Ensure MongoDB is installed and running via MongoDB Compass or Service Manager.')
        
        # Using Port 5001 to avoid common Windows conflicts with Port 5000
        print("Attempting to start Flask server on http://127.0.0.1:5001")
        app.run(host='127.0.0.1', port=5001, debug=True, use_reloader=False)
    except Exception as e:
        print(f"CRITICAL ERROR: Could not start application: {e}")
