"""
Konnectr - Influencer Marketing and Lead Management System
Main Flask Application
Final Year Undergraduate Project
"""
#pip3 install flask
from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from functools import wraps
import sqlite3
import os
from datetime import datetime
import csv
import io

app = Flask(__name__)
app.secret_key = 'konnectr_secret_key_2024'
app.config['DATABASE'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')

# Create uploads folder if not exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database connection helper
def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('company', 'influencer')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Influencer profiles table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS influencer_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            followers INTEGER DEFAULT 0,
            engagement REAL DEFAULT 0,
            category TEXT DEFAULT '',
            pricing REAL DEFAULT 0,
            social_link TEXT DEFAULT '',
            bio TEXT DEFAULT '',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Campaigns table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            budget REAL DEFAULT 0,
            description TEXT DEFAULT '',
            start_date DATE DEFAULT CURRENT_DATE,
            end_date DATE DEFAULT CURRENT_DATE,
            category TEXT DEFAULT '',
            requirements TEXT DEFAULT '',
            social_link TEXT DEFAULT '',
            status TEXT DEFAULT 'draft' CHECK(status IN ('draft', 'active', 'completed', 'cancelled')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Campaign assignments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS campaign_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER NOT NULL,
            influencer_id INTEGER NOT NULL,
            agreed_price REAL DEFAULT 0,
            status TEXT DEFAULT 'invited' CHECK(status IN ('invited', 'accepted', 'rejected', 'completed')),
            post_link TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE,
            FOREIGN KEY (influencer_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(campaign_id, influencer_id)
        )
    ''')
    
    # Leads table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT DEFAULT '',
            message TEXT DEFAULT '',
            source TEXT DEFAULT 'direct',
            status TEXT DEFAULT 'new' CHECK(status IN ('new', 'contacted', 'qualified', 'converted', 'lost')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def company_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'company':
            flash('Access denied. Company account required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def influencer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'influencer':
            flash('Access denied. Influencer account required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', '').strip()
        
        if not all([name, email, password, role]):
            flash('All fields are required', 'danger')
            return render_template('register.html')
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                          (name, email, password, role))
            user_id = cursor.lastrowid
            
            # Create empty profile for influencer
            if role == 'influencer':
                cursor.execute('INSERT INTO influencer_profiles (user_id) VALUES (?)', (user_id,))
            
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered', 'danger')
            return render_template('register.html')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        if not all([email, password]):
            flash('Please enter email and password', 'danger')
            return render_template('login.html')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ? AND password = ?', (email, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor()
    stats = {}
    
    if session['role'] == 'company':
        # Company stats
        cursor.execute('SELECT COUNT(*) FROM campaigns WHERE company_id = ?', (session['user_id'],))
        stats['campaigns'] = cursor.fetchone()[0]
        
        cursor.execute('''SELECT COUNT(*) FROM leads l 
                         JOIN campaigns c ON l.campaign_id = c.id 
                         WHERE c.company_id = ?''', (session['user_id'],))
        stats['leads'] = cursor.fetchone()[0]
        
        # Recent campaigns
        cursor.execute('''SELECT * FROM campaigns WHERE company_id = ? ORDER BY created_at DESC LIMIT 5''',
                      (session['user_id'],))
        recent = cursor.fetchall()
        
    elif session['role'] == 'influencer':
        # Influencer stats
        cursor.execute('''SELECT COUNT(*) FROM campaign_assignments WHERE influencer_id = ?''',
                      (session['user_id'],))
        stats['assignments'] = cursor.fetchone()[0]
        
        cursor.execute('''SELECT COUNT(*) FROM campaign_assignments WHERE influencer_id = ? AND status = 'accepted' ''',
                      (session['user_id'],))
        stats['active'] = cursor.fetchone()[0]
        
        # Recent assignments
        cursor.execute('''SELECT ca.*, c.name as campaign_name, c.category, u.name as company_name
                         FROM campaign_assignments ca
                         JOIN campaigns c ON ca.campaign_id = c.id
                         JOIN users u ON c.company_id = u.id
                         WHERE ca.influencer_id = ? ORDER BY ca.created_at DESC LIMIT 5''',
                      (session['user_id'],))
        recent = cursor.fetchall()
    
    conn.close()
    return render_template('dashboard.html', stats=stats, recent=recent)

# ==================== INFLUENCER PROFILE ====================

@app.route('/profile', methods=['GET', 'POST'])
@login_required
@influencer_required
def profile():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        followers = request.form.get('followers', 0)
        engagement = request.form.get('engagement', 0)
        category = request.form.get('category', '').strip()
        pricing = request.form.get('pricing', 0)
        social_link = request.form.get('social_link', '').strip()
        bio = request.form.get('bio', '').strip()
        
        cursor.execute('''UPDATE influencer_profiles 
                         SET followers = ?, engagement = ?, category = ?, 
                             pricing = ?, social_link = ?, bio = ?
                         WHERE user_id = ?''',
                      (followers, engagement, category, pricing, social_link, bio, session['user_id']))
        conn.commit()
        flash('Profile updated successfully!', 'success')
    
    # Get profile
    cursor.execute('SELECT * FROM influencer_profiles WHERE user_id = ?', (session['user_id'],))
    profile = cursor.fetchone()
    
    # Get user info
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()
    
    conn.close()
    return render_template('profile.html', profile=profile, user=user)

# ==================== SEARCH INFLUENCERS ====================

@app.route('/search')
@login_required
@company_required
def search_influencers():
    category = request.args.get('category', '').strip()
    min_followers = request.args.get('min_followers', '')
    max_followers = request.args.get('max_followers', '')
    
    conn = get_db()
    cursor = conn.cursor()
    
    query = '''SELECT u.*, p.*, u.id as user_id FROM users u
               LEFT JOIN influencer_profiles p ON u.id = p.user_id
               WHERE u.role = 'influencer' '''
    params = []
    
    if category:
        query += ' AND p.category LIKE ?'
        params.append(f'%{category}%')
    
    if min_followers:
        query += ' AND p.followers >= ?'
        params.append(int(min_followers))
    
    if max_followers:
        query += ' AND p.followers <= ?'
        params.append(int(max_followers))
    
    query += ' ORDER BY p.followers DESC'
    
    cursor.execute(query, params)
    influencers = cursor.fetchall()
    conn.close()
    
    return render_template('search.html', influencers=influencers)

@app.route('/view_influencer/<int:influencer_id>')
@login_required
@company_required
def view_influencer(influencer_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT u.*, p.*, u.id as user_id FROM users u
                     LEFT JOIN influencer_profiles p ON u.id = p.user_id
                     WHERE u.id = ? AND u.role = 'influencer' ''', (influencer_id,))
    influencer = cursor.fetchone()
    
    if not influencer:
        flash('Influencer not found', 'danger')
        return redirect(url_for('search_influencers'))
    
    # Get company's campaigns for assignment
    cursor.execute('SELECT * FROM campaigns WHERE company_id = ?', (session['user_id'],))
    campaigns = cursor.fetchall()
    
    conn.close()
    return render_template('view_influencer.html', influencer=influencer, campaigns=campaigns)

# ==================== CAMPAIGN MANAGEMENT ====================

@app.route('/campaigns')
@login_required
@company_required
def campaigns():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM campaigns WHERE company_id = ? ORDER BY created_at DESC',
                  (session['user_id'],))
    campaigns = cursor.fetchall()
    conn.close()
    return render_template('campaigns.html', campaigns=campaigns)

@app.route('/campaign/create', methods=['GET', 'POST'])
@login_required
@company_required
def create_campaign():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        budget = request.form.get('budget', 0)
        description = request.form.get('description', '').strip()
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        category = request.form.get('category', '').strip()
        requirements = request.form.get('requirements', '').strip()
        social_link = request.form.get('social_link', '').strip()
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO campaigns 
                         (company_id, name, budget, description, start_date, end_date, category, requirements, social_link, status)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')''',
                      (session['user_id'], name, budget, description, start_date, end_date, category, requirements, social_link))
        conn.commit()
        conn.close()
        
        flash('Campaign created successfully!', 'success')
        return redirect(url_for('campaigns'))
    
    return render_template('create_campaign.html')

@app.route('/campaign/<int:campaign_id>')
@login_required
@company_required
def view_campaign(campaign_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM campaigns WHERE id = ? AND company_id = ?',
                  (campaign_id, session['user_id']))
    campaign = cursor.fetchone()
    
    if not campaign:
        flash('Campaign not found', 'danger')
        return redirect(url_for('campaigns'))
    
    # Get assigned influencers
    cursor.execute('''SELECT ca.*, u.name as influencer_name
                     FROM campaign_assignments ca
                     JOIN users u ON ca.influencer_id = u.id
                     WHERE ca.campaign_id = ?''', (campaign_id,))
    assignments = cursor.fetchall()
    
    # Get leads
    cursor.execute('SELECT * FROM leads WHERE campaign_id = ? ORDER BY created_at DESC', (campaign_id,))
    leads = cursor.fetchall()
    
    conn.close()
    return render_template('view_campaign.html', campaign=campaign, assignments=assignments, leads=leads)

@app.route('/campaign/edit/<int:campaign_id>', methods=['GET', 'POST'])
@login_required
@company_required
def edit_campaign(campaign_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM campaigns WHERE id = ? AND company_id = ?',
                  (campaign_id, session['user_id']))
    campaign = cursor.fetchone()
    
    if not campaign:
        flash('Campaign not found', 'danger')
        conn.close()
        return redirect(url_for('campaigns'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        budget = request.form.get('budget', 0)
        description = request.form.get('description', '').strip()
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        category = request.form.get('category', '').strip()
        requirements = request.form.get('requirements', '').strip()
        social_link = request.form.get('social_link', '').strip()
        status = request.form.get('status', '').strip()
        
        cursor.execute('''UPDATE campaigns SET name = ?, budget = ?, description = ?,
                         start_date = ?, end_date = ?, category = ?, requirements = ?, social_link = ?, status = ?
                         WHERE id = ?''',
                      (name, budget, description, start_date, end_date, category, requirements, social_link, status, campaign_id))
        conn.commit()
        flash('Campaign updated successfully!', 'success')
        conn.close()
        return redirect(url_for('campaigns'))
    
    conn.close()
    return render_template('edit_campaign.html', campaign=campaign)

@app.route('/assign_influencer', methods=['POST'])
@login_required
@company_required
def assign_influencer():
    campaign_id = request.form.get('campaign_id')
    influencer_id = request.form.get('influencer_id')
    agreed_price = request.form.get('agreed_price', 0)
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''INSERT INTO campaign_assignments (campaign_id, influencer_id, agreed_price, status)
                         VALUES (?, ?, ?, 'invited')''',
                      (campaign_id, influencer_id, agreed_price))
        conn.commit()
        flash('Influencer invited successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Influencer already assigned to this campaign', 'warning')
    
    conn.close()
    return redirect(url_for('view_influencer', influencer_id=influencer_id))

@app.route('/my_campaigns')
@login_required
@influencer_required
def my_campaigns():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''SELECT ca.*, c.name as campaign_name, c.category, c.budget, c.start_date, c.end_date, c.social_link, u.name as company_name
                     FROM campaign_assignments ca
                     JOIN campaigns c ON ca.campaign_id = c.id
                     JOIN users u ON c.company_id = u.id
                     WHERE ca.influencer_id = ? ORDER BY ca.created_at DESC''',
                  (session['user_id'],))
    assignments = cursor.fetchall()
    conn.close()
    return render_template('my_campaigns.html', assignments=assignments)

@app.route('/update_assignment/<int:assignment_id>', methods=['POST'])
@login_required
@influencer_required
def update_assignment(assignment_id):
    status = request.form.get('status')
    post_link = request.form.get('post_link', '').strip()
    
    if status not in ['accepted', 'rejected']:
        flash('Invalid status', 'danger')
        return redirect(url_for('my_campaigns'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # If accepting and post_link is provided, update both status and post_link
    if status == 'accepted' and post_link:
        cursor.execute('UPDATE campaign_assignments SET status = ?, post_link = ? WHERE id = ? AND influencer_id = ?',
                      (status, post_link, assignment_id, session['user_id']))
    else:
        cursor.execute('UPDATE campaign_assignments SET status = ? WHERE id = ? AND influencer_id = ?',
                      (status, assignment_id, session['user_id']))
    
    conn.commit()
    conn.close()
    
    flash(f'Campaign {status} successfully!', 'success')
    return redirect(url_for('my_campaigns'))

@app.route('/submit_post_link/<int:assignment_id>', methods=['POST'])
@login_required
@influencer_required
def submit_post_link(assignment_id):
    post_link = request.form.get('post_link', '').strip()
    
    if not post_link:
        flash('Please enter a valid post link', 'danger')
        return redirect(url_for('my_campaigns'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Verify assignment belongs to this influencer and is accepted
    cursor.execute('''SELECT * FROM campaign_assignments 
                     WHERE id = ? AND influencer_id = ? AND status = 'accepted' ''',
                  (assignment_id, session['user_id']))
    assignment = cursor.fetchone()
    
    if not assignment:
        flash('Assignment not found or not yet accepted', 'danger')
        conn.close()
        return redirect(url_for('my_campaigns'))
    
    # Update post link
    cursor.execute('UPDATE campaign_assignments SET post_link = ? WHERE id = ?',
                  (post_link, assignment_id))
    conn.commit()
    conn.close()
    
    flash('Post link submitted successfully! Company can now monitor your content.', 'success')
    return redirect(url_for('my_campaigns'))

# ==================== LEADS ====================

@app.route('/lead_form/<int:campaign_id>', methods=['GET', 'POST'])
def lead_form(campaign_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM campaigns WHERE id = ?', (campaign_id,))
    campaign = cursor.fetchone()
    conn.close()
    
    if not campaign:
        flash('Campaign not found', 'danger')
        return redirect(url_for('index'))
    
    # Get source from query parameter (e.g., ?source=instagram)
    source = request.args.get('source', 'direct').strip()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        message = request.form.get('message', '').strip()
        lead_source = request.form.get('source', 'direct').strip()
        
        if not all([name, email]):
            flash('Name and email are required', 'danger')
            return render_template('lead_form.html', campaign=campaign, source=source)
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO leads (campaign_id, name, email, phone, message, source)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                      (campaign_id, name, email, phone, message, lead_source))
        conn.commit()
        conn.close()
        
        flash('Thank you for your interest! We will contact you soon.', 'success')
        return redirect(url_for('index'))
    
    return render_template('lead_form.html', campaign=campaign, source=source)

@app.route('/campaign/profile/<int:campaign_id>')
def campaign_profile(campaign_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # Get campaign details with company name
    cursor.execute('''SELECT c.*, u.name as company_name FROM campaigns c
                     JOIN users u ON c.company_id = u.id
                     WHERE c.id = ?''', (campaign_id,))
    campaign = cursor.fetchone()
    conn.close()
    
    if not campaign:
        flash('Campaign not found', 'danger')
        return redirect(url_for('index'))
    
    return render_template('campaign_profile.html', campaign=campaign)

@app.route('/leads')
@login_required
@company_required
def leads():
    campaign_filter = request.args.get('campaign', '').strip()
    search = request.args.get('search', '').strip()
    source_filter = request.args.get('source', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get campaigns for filter dropdown
    cursor.execute('SELECT * FROM campaigns WHERE company_id = ?', (session['user_id'],))
    campaigns = cursor.fetchall()
    
    # Build leads query
    query = '''SELECT l.*, c.name as campaign_name FROM leads l
               JOIN campaigns c ON l.campaign_id = c.id
               WHERE c.company_id = ?'''
    params = [session['user_id']]
    
    if campaign_filter:
        query += ' AND l.campaign_id = ?'
        params.append(int(campaign_filter))
    
    if source_filter:
        query += ' AND l.source = ?'
        params.append(source_filter)
    
    if search:
        query += ' AND (l.name LIKE ? OR l.email LIKE ?)'
        params.append(f'%{search}%')
        params.append(f'%{search}%')
    
    query += ' ORDER BY l.created_at DESC'
    
    cursor.execute(query, params)
    leads_data = cursor.fetchall()
    conn.close()
    
    return render_template('leads.html', leads=leads_data, campaigns=campaigns, sources=['direct', 'instagram', 'facebook', 'twitter', 'other'])

@app.route('/update_lead/<int:lead_id>', methods=['POST'])
@login_required
@company_required
def update_lead(lead_id):
    status = request.form.get('status')
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Verify ownership
    cursor.execute('''SELECT l.id FROM leads l
                     JOIN campaigns c ON l.campaign_id = c.id
                     WHERE l.id = ? AND c.company_id = ?''', (lead_id, session['user_id']))
    if not cursor.fetchone():
        flash('Lead not found', 'danger')
        conn.close()
        return redirect(url_for('leads'))
    
    cursor.execute('UPDATE leads SET status = ? WHERE id = ?', (status, lead_id))
    conn.commit()
    conn.close()
    
    flash('Lead status updated!', 'success')
    return redirect(url_for('leads'))

@app.route('/export_leads')
@login_required
@company_required
def export_leads():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''SELECT l.*, c.name as campaign_name FROM leads l
                     JOIN campaigns c ON l.campaign_id = c.id
                     WHERE c.company_id = ? ORDER BY l.created_at DESC''',
                  (session['user_id'],))
    leads_data = cursor.fetchall()
    conn.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Campaign', 'Name', 'Email', 'Phone', 'Message', 'Source', 'Status', 'Date'])
    
    for lead in leads_data:
        writer.writerow([lead['id'], lead['campaign_name'], lead['name'], lead['email'],
                        lead['phone'], lead['message'], lead['source'], lead['status'], lead['created_at']])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=leads.csv'
    return response

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
