# Konnectr - Influencer Marketing and Lead Management System (Flask Version)

**Final Year Undergraduate Project - Flask + SQLite Implementation**

---

## 1. PROJECT ABSTRACT

**Konnectr** is a web-based Influencer Marketing and Lead Management System designed to bridge the gap between companies seeking marketing opportunities and social media influencers looking for collaboration opportunities. The system provides a unified platform where companies can create marketing campaigns, discover suitable influencers based on various criteria, and manage customer leads generated through campaigns. Influencers can create and maintain their profiles, showcasing their reach, engagement rates, and pricing to attract potential business partners.

The system is built using **Python Flask** as the backend framework, **SQLite** as the lightweight database, and **Bootstrap 5** for responsive frontend design. This technology stack was chosen for its simplicity, ease of understanding, and suitability for academic projects, making it perfect for viva demonstrations and explanations.

**Keywords:** Influencer Marketing, Lead Management, Flask, SQLite, Campaign Management, Social Media Marketing

---

## 2. INTRODUCTION

### 2.1 Background
In today's digital age, influencer marketing has become one of the most effective strategies for brand promotion. Companies are constantly looking for social media influencers who can promote their products to a targeted audience. However, finding the right influencer and managing the collaboration process can be challenging without a proper system in place.

### 2.2 Problem Statement
Traditional methods of finding influencers through manual searching on social media platforms are time-consuming and inefficient. There is a need for a centralized system that:
- Allows companies to easily discover and filter influencers
- Enables influencers to showcase their metrics and availability
- Manages the campaign lifecycle from creation to completion
- Captures and manages leads generated through influencer campaigns

### 2.3 Objectives
The primary objectives of this project are:
1. To create a user-friendly platform connecting companies and influencers
2. To implement a search and filtering system for influencer discovery
3. To develop a campaign management module for tracking collaborations
4. To build a lead generation and management system
5. To provide reporting capabilities for campaign performance

### 2.4 Scope
The system covers:
- User registration and authentication (Company and Influencer roles)
- Influencer profile creation and management
- Campaign creation, assignment, and tracking
- Lead capture through public forms
- Lead management with filtering and export capabilities
- Basic dashboard and reporting features

---

## 3. SYSTEM ARCHITECTURE

### 3.1 Architecture Overview
Konnectr follows a **3-Tier Architecture** pattern:

```
┌─────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                    │
│         (HTML Templates, Bootstrap CSS, JavaScript)      │
├─────────────────────────────────────────────────────────┤
│                    APPLICATION LAYER                     │
│              (Python Flask Framework)                    │
│  - Route Handling    - Session Management                │
│  - Form Validation   - Business Logic                    │
├─────────────────────────────────────────────────────────┤
│                     DATA LAYER                         │
│                (SQLite Database)                         │
│   - users              - influencer_profiles             │
│   - campaigns          - campaign_assignments           │
│   - leads                                              │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | HTML5, CSS3, Bootstrap 5 | User Interface |
| Backend | Python Flask | Server-side Logic |
| Database | SQLite | Data Storage |
| Server | Flask Development Server | Application Hosting |

### 3.3 Request-Response Flow

```
User Request → Flask Router → View Function → Database Query → 
Template Rendering → HTML Response → User Browser
```

### 3.4 DFD Level 0 (Context Diagram)

```
                    ┌─────────────────┐
                    │   Konnectr      │
      ┌─────────────┤    System       ├─────────────┐
      │             │                 │             │
      │             └────────┬────────┘             │
      │                      │                        │
┌─────▼─────┐      ┌─────────▼──────────┐     ┌──────▼──────┐
│  Company  │      │                    │     │  Influencer │
│   User    │◄────►│  Lead Database     │◄────►│    User     │
└───────────┘      │                    │     └─────────────┘
                   └────────────────────┘
```

### 3.5 DFD Level 1

**Company User Flow:**
```
Company → Register/Login → Dashboard → Create Campaign → Search Influencers
                                                               ↓
Leads ←── View Leads ←── Campaign Details ←── Assign Influencer ←─┘
```

**Influencer User Flow:**
```
Influencer → Register/Login → Dashboard → Edit Profile ←── View/Accept Campaigns
```

---

## 4. MODULE DESCRIPTION

### Module 1: User Authentication Module

**Purpose:** Handle user registration, login, logout, and session management.

**Features:**
- User registration with role selection (Company/Influencer)
- Login with email and password
- Session-based authentication using Flask session
- Logout functionality
- Flash messages for user feedback

**Routes:**
- `/register` - Registration page
- `/login` - Login page
- `/logout` - Logout handler

**Key Code:**
```python
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        # Validation and session creation
```

---

### Module 2: Influencer Profile Management Module

**Purpose:** Allow influencers to create and manage their professional profiles.

**Features:**
- Edit profile information (bio, category, pricing)
- Update follower count and engagement rate
- Add social media links
- View profile statistics

**Database Table:** `influencer_profiles`
- `id` (Primary Key)
- `user_id` (Foreign Key → users.id)
- `followers`, `engagement`, `category`, `pricing`, `social_link`, `bio`

**Routes:**
- `/profile` - Edit profile (GET/POST)

---

### Module 3: Influencer Search & Selection Module

**Purpose:** Enable companies to discover and select influencers for campaigns.

**Features:**
- Search by content category
- Filter by follower count range
- View detailed influencer profiles
- Assign influencers to campaigns with agreed pricing

**Routes:**
- `/search` - Search page with filters
- `/view_influencer/<id>` - Detailed profile view

---

### Module 4: Campaign Management Module

**Purpose:** Manage marketing campaigns throughout their lifecycle.

**Features:**
- Create campaigns with name, budget, description, dates
- Edit campaign details and status
- View assigned influencers and leads
- Campaign status tracking (draft, active, completed, cancelled)

**Database Table:** `campaigns`
- `id` (Primary Key)
- `company_id` (Foreign Key → users.id)
- `name`, `budget`, `description`, `start_date`, `end_date`
- `category`, `requirements`, `status`

**Routes:**
- `/campaigns` - List all campaigns
- `/campaign/create` - Create new campaign
- `/campaign/<id>` - View campaign details
- `/campaign/edit/<id>` - Edit campaign

---

### Module 5: Lead Generation Module

**Purpose:** Collect customer leads through public-facing forms.

**Features:**
- Public lead form for each campaign
- Collect name, email, phone, message
- Automatic association with campaign
- Success feedback after submission

**Database Table:** `leads`
- `id` (Primary Key)
- `campaign_id` (Foreign Key → campaigns.id)
- `name`, `email`, `phone`, `message`, `status`

**Routes:**
- `/lead_form/<campaign_id>` - Public lead form

---

### Module 6: Lead Management Module

**Purpose:** Allow companies to manage and export collected leads.

**Features:**
- View all leads with filtering by campaign
- Search leads by name or email
- Update lead status (new, contacted, qualified, converted, lost)
- Export leads to CSV format
- Dashboard statistics

**Routes:**
- `/leads` - Lead management page
- `/export_leads` - CSV export
- `/update_lead/<id>` - Status update

---

## 5. ER DIAGRAM EXPLANATION

### Entity Relationship Diagram Description

**Entities and Relationships:**

1. **USERS** (Central Entity)
   - Attributes: id, name, email, password, role, created_at
   - Can be either COMPANY or INFLUENCER (role attribute)

2. **INFLUENCER_PROFILES**
   - One-to-One relationship with USERS
   - Each influencer has exactly one profile
   - Foreign Key: user_id → users.id
   - Attributes: followers, engagement, category, pricing, social_link, bio

3. **CAMPAIGNS**
   - Many-to-One relationship with USERS (Company)
   - Each company can create multiple campaigns
   - Foreign Key: company_id → users.id
   - Attributes: name, budget, description, dates, category, status

4. **CAMPAIGN_ASSIGNMENTS** (Junction Table)
   - Many-to-Many relationship between CAMPAIGNS and USERS (Influencers)
   - Represents influencer participation in campaigns
   - Foreign Keys: campaign_id → campaigns.id, influencer_id → users.id
   - Additional attributes: agreed_price, status

5. **LEADS**
   - Many-to-One relationship with CAMPAIGNS
   - Each campaign can have multiple leads
   - Foreign Key: campaign_id → campaigns.id
   - Attributes: name, email, phone, message, status, created_at

**Relationship Summary:**
```
users (1) ──────── (1) influencer_profiles
   │
   │ (1:N)
   ▼
campaigns (1) ─────── (N) leads
   │
   │ (M:N via campaign_assignments)
   ▼
users (influencers)
```

---

## 6. DATABASE SCHEMA WITH SQL

### Complete SQLite Schema

```sql
-- Users Table (Stores both Companies and Influencers)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('company', 'influencer')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Influencer Profiles Table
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
);

-- Campaigns Table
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
    status TEXT DEFAULT 'draft' CHECK(status IN ('draft', 'active', 'completed', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Campaign Assignments (Many-to-Many between Campaigns and Influencers)
CREATE TABLE IF NOT EXISTS campaign_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id INTEGER NOT NULL,
    influencer_id INTEGER NOT NULL,
    agreed_price REAL DEFAULT 0,
    status TEXT DEFAULT 'invited' CHECK(status IN ('invited', 'accepted', 'rejected', 'completed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE,
    FOREIGN KEY (influencer_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(campaign_id, influencer_id)
);

-- Leads Table
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT DEFAULT '',
    message TEXT DEFAULT '',
    status TEXT DEFAULT 'new' CHECK(status IN ('new', 'contacted', 'qualified', 'converted', 'lost')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE CASCADE
);
```

**Primary Keys:**
- All tables use `id` as INTEGER PRIMARY KEY AUTOINCREMENT

**Foreign Keys:**
- `influencer_profiles.user_id` → `users.id`
- `campaigns.company_id` → `users.id`
- `campaign_assignments.campaign_id` → `campaigns.id`
- `campaign_assignments.influencer_id` → `users.id`
- `leads.campaign_id` → `campaigns.id`

---

## 7. COMPLETE FOLDER STRUCTURE

```
Influencer Marketing/
│
├── app.py                 # Main Flask application file
├── requirements.txt       # Python dependencies
├── database.db           # SQLite database (created automatically)
│
├── templates/            # HTML Templates
│   ├── base.html        # Base template with navbar and footer
│   ├── index.html       # Landing page
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── dashboard.html   # Role-based dashboard
│   ├── profile.html     # Influencer profile management
│   ├── search.html      # Influencer search page
│   ├── view_influencer.html  # Influencer detail view
│   ├── campaigns.html   # Campaign list
│   ├── create_campaign.html  # Create campaign form
│   ├── view_campaign.html    # Campaign detail view
│   ├── edit_campaign.html    # Edit campaign form
│   ├── my_campaigns.html     # Influencer assignments
│   ├── lead_form.html   # Public lead form
│   └── leads.html       # Lead management page
│
└── static/              # Static assets
    └── css/
        └── style.css    # Custom styles
```

---

## 8. COMPLETE SOURCE CODE

All source code files have been created in the project directory:

### Main Application File:
- **app.py** - Contains all Flask routes, database logic, and application configuration

### Template Files (templates/):
- **base.html** - Base layout with Bootstrap navigation
- **index.html** - Home page with features
- **login.html** - User login form
- **register.html** - User registration form
- **dashboard.html** - Dashboard with statistics
- **profile.html** - Influencer profile editor
- **search.html** - Influencer search with filters
- **view_influencer.html** - Influencer detail view
- **campaigns.html** - Campaign list
- **create_campaign.html** - Campaign creation form
- **view_campaign.html** - Campaign details
- **edit_campaign.html** - Campaign editor
- **my_campaigns.html** - Influencer's assigned campaigns
- **lead_form.html** - Public lead generation form
- **leads.html** - Lead management interface

### Static Files (static/css/):
- **style.css** - Custom CSS styles

### Configuration:
- **requirements.txt** - Python package dependencies

---

## 9. HOW TO RUN THE PROJECT

### Prerequisites
- Python 3.7 or higher installed
- pip package manager

### Step-by-Step Installation

**Step 1: Install Python**
Download and install Python from https://www.python.org/downloads/

**Step 2: Open Project Folder**
```bash
cd "d:\projects\Influencer Marketing"
```

**Step 3: Create Virtual Environment (Recommended)**
```bash
python -m venv venv
```

**Step 4: Activate Virtual Environment**
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

**Step 5: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 6: Run the Application**
```bash
python app.py
```

**Step 7: Access the Application**
Open your web browser and go to:
```
http://localhost:5000
```

### Default Demo Accounts
After first run, register these accounts or create your own:
- **Company:** Email: tech@example.com, Password: 123
- **Influencer:** Email: sarah@example.com, Password: 123

---

## 10. SAMPLE TEST DATA

### Sample Users (to insert manually or register via UI):

**Companies:**
| Name | Email | Password | Role |
|------|-------|----------|------|
| TechCorp | tech@example.com | 123 | company |
| FashionBrand | fashion@example.com | 123 | company |

**Influencers:**
| Name | Email | Password | Role |
|------|-------|----------|------|
| Sarah Johnson | sarah@example.com | 123 | influencer |
| Mike Chen | mike@example.com | 123 | influencer |
| Emma Wilson | emma@example.com | 123 | influencer |

### Sample Influencer Profiles:

**Sarah (Fashion Influencer):**
- Followers: 50,000
- Engagement: 4.5%
- Category: Fashion
- Pricing: $500 per post
- Bio: "Fashion blogger sharing daily outfits and style tips"

**Mike (Tech Influencer):**
- Followers: 100,000
- Engagement: 3.8%
- Category: Technology
- Pricing: $800 per post
- Bio: "Tech reviewer and gadget enthusiast"

### Sample Campaign:

**TechCorp Summer Sale Campaign:**
- Budget: $5000
- Description: "Promote our summer tech sale with unboxing videos"
- Duration: 2024-07-01 to 2024-08-01
- Category: Technology
- Status: Active

---

## 11. FUTURE ENHANCEMENTS

1. **Payment Integration:** Add payment gateway for processing influencer payments
2. **Real-time Chat:** Implement messaging system between companies and influencers
3. **Analytics Dashboard:** Advanced reporting with charts and graphs
4. **Email Notifications:** Automated emails for campaign updates and invites
5. **Content Upload:** Allow influencers to submit content for approval
6. **Review System:** Companies can rate influencers and vice versa
7. **API Development:** REST API for mobile app integration
8. **Multi-language Support:** Support for multiple languages
9. **Advanced Search:** Filter by location, age demographic, etc.
10. **Portfolio Gallery:** Image/video portfolio for influencers

---

## 12. CONCLUSION

**Konnectr** successfully demonstrates a complete web application development cycle suitable for an undergraduate final year project. The system achieves all its stated objectives:

✓ Successfully connects companies with influencers
✓ Provides efficient search and filtering capabilities
✓ Manages campaign lifecycle from creation to completion
✓ Captures and manages leads effectively
✓ Offers a clean, responsive user interface
✓ Uses simple, beginner-friendly technologies (Flask + SQLite)

The project showcases understanding of:
- Web application architecture (3-tier)
- Database design and relationships (ER modeling)
- Server-side programming with Python
- Frontend development with HTML/CSS/Bootstrap
- Session management and authentication
- CRUD operations and data filtering

The modular design and clear code structure make it easy to explain during viva presentations, while the functional completeness demonstrates practical software development skills.

---

## 13. VIVA QUESTIONS WITH ANSWERS

### Q1: What is the purpose of this project?
**A:** Konnectr is an Influencer Marketing and Lead Management System that connects companies with social media influencers for marketing campaigns and helps manage customer leads generated through these campaigns.

### Q2: What technologies did you use?
**A:** Python Flask (backend), SQLite (database), HTML/CSS with Bootstrap 5 (frontend). No complex frameworks to ensure simplicity for academic understanding.

### Q3: Why did you choose Flask over Django?
**A:** Flask is lightweight, easier to understand, and perfect for small to medium projects. It has less boilerplate code, making it ideal for academic projects where code clarity is important.

### Q4: Why SQLite instead of MySQL?
**A:** SQLite is serverless, requires no setup, stores data in a single file, and is perfect for development and small applications. It demonstrates database concepts without configuration complexity.

### Q5: Explain the database schema.
**A:** The database has 5 tables: users (stores company and influencer accounts), influencer_profiles (stores influencer metrics), campaigns (stores campaign details), campaign_assignments (junction table for many-to-many relationship), and leads (stores customer leads).

### Q6: What is the relationship between users and campaigns?
**A:** One-to-Many relationship. One company (user) can create multiple campaigns, but each campaign belongs to one company.

### Q7: How does the authentication work?
**A:** I use Flask's built-in session management. When a user logs in, their user_id, name, and role are stored in the session. The login_required decorator checks for session data before allowing access to protected routes.

### Q8: What security measures did you implement?
**A:** Session-based authentication, role-based access control (company vs influencer routes), SQL injection prevention using parameterized queries, and password storage (Note: For production, use password hashing with werkzeug.security).

### Q9: Explain the search functionality.
**A:** The search page accepts category, min_followers, and max_followers as GET parameters. The backend constructs a dynamic SQL query with WHERE clauses based on provided filters and displays matching influencers.

### Q10: How does the lead generation work?
**A:** Each campaign has a unique public URL (/lead_form/<campaign_id>) that can be shared. Visitors fill out their details, which are stored in the leads table with the campaign_id foreign key linking them to the specific campaign.

### Q11: What is Bootstrap and why did you use it?
**A:** Bootstrap is a CSS framework that provides pre-built components and responsive design. It allows creating professional-looking interfaces quickly without writing extensive custom CSS.

### Q12: How do you handle form submissions?
**A:** Flask routes check request.method. For POST requests, form data is retrieved using request.form.get(), validated, and processed. Success/error messages are displayed using Flask's flash() system.

### Q13: Explain the 3-tier architecture.
**A:** Presentation layer (HTML/Bootstrap), Application layer (Flask routes and logic), and Data layer (SQLite database). This separation makes the application modular and easier to maintain.

### Q14: What is a decorator in Flask?
**A:** Decorators like @app.route() and @login_required are functions that wrap other functions to add functionality. For example, @login_required checks authentication before executing the view function.

### Q15: How do you export leads to CSV?
**A:** I use Python's csv module to write query results to a StringIO object, then create a Flask response with CSV mimetype and appropriate headers for file download.

### Q16: What challenges did you face?
**A:** Managing different user roles (company vs influencer) required careful route protection. Database relationships (many-to-many) needed proper junction tables. Creating a clean UI with limited custom CSS was challenging but Bootstrap helped.

### Q17: How can this project be extended?
**A:** Future enhancements include payment integration, real-time chat, advanced analytics with charts, email notifications, REST API for mobile apps, and AI-powered influencer matching.

### Q18: What is the significance of the campaign_assignments table?
**A:** It's a junction table implementing a many-to-many relationship between campaigns and influencers. It also stores additional data like agreed_price and status (invited/accepted/rejected).

### Q19: How do you prevent SQL injection?
**A:** By using parameterized queries with placeholders (?). User input is never directly concatenated into SQL strings. The database driver handles proper escaping of input values.

### Q20: What did you learn from this project?
**A:** I learned full-stack web development using Python, database design with relationships, session-based authentication, responsive UI design with Bootstrap, and the importance of modular code organization. It provided hands-on experience with the complete software development lifecycle.

---

## PROJECT COMPLETION SUMMARY

**Total Files Created:** 17
- 1 Python application file (app.py)
- 14 HTML template files
- 1 CSS file
- 1 requirements.txt file

**All modules implemented:**
✓ User Authentication
✓ Influencer Profile Management
✓ Influencer Search & Selection
✓ Campaign Management
✓ Lead Generation
✓ Lead Management & Reporting

**Ready to run with:** `python app.py`

**Access at:** http://localhost:5000

---

*Project completed for Final Year Undergraduate Degree*
*Konnectr - Connecting Brands with Influencers*
