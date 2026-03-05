CyberSecure – Secure E‑Commerce Platform
CyberSecure is a Django‑based secure e‑commerce and service portal designed for CSCE 4560 (Secure E‑Commerce). The project emphasizes authentication security, access control, password‑reset workflows, and secure service ordering.

This README provides everything a teammate needs to set up the project locally, run the server, and contribute safely.

🚀 Project Features
User registration, login, logout

Secure password reset via email (Gmail SMTP)

Role‑based access control (Admin vs. User)

Catalog browsing and service ordering

Admin dashboard for catalog and order management

Hardened authentication middleware

Clean Bootstrap‑based UI

Production‑ready email templates

Modular Django app structure

📁 Project Structure

CyberSecure/
│
├── accounts/        # Authentication, registration, login, password reset
├── catalog/         # Service catalog models, views, templates
├── core/            # Global settings, URLs, WSGI/ASGI
├── orderapp/        # Order creation and processing
├── orders/          # Order models and admin integration
├── portal/          # User dashboard, admin dashboard, middleware
├── templates/       # All HTML templates (accounts, portal, registration)
├── sent_emails/     # Local email backend output (ignored in production)
├── manage.py
└── requirements.txt

🛠️ Local Setup Instructions
These steps must be completed after cloning the repository.

1. Install Python
Install Python 3.12 (or the version used by the team).

Verify:

python --version


2. Create a Virtual Environment

python -m venv venv


Activate it:

Windows:

venv\Scripts\activate

macOS/Linux:

source venv/bin/activate

You should now see (venv) in your terminal.


3. Install Dependencies

pip install -r requirements.txt

This installs Django and all required packages.


4. Apply Migrations

python manage.py migrate


5. Run the Development Server

python manage.py runserver


Then Visit:

http://127.0.0.1:8000/


📬 Email Configuration (Password Reset)
CyberSecure uses Gmail SMTP for password reset emails.

To enable email sending:

Create a Gmail App Password

Add the credentials to core/settings.py:

EMAIL_HOST_USER = "your_email@gmail.com"
EMAIL_HOST_PASSWORD = "your_app_password"

This allows password reset emails to be delivered to real inboxes.

👥 Git Workflow for Team Members

Clone the repository:

git clone https://csegitlab.engineering.unt.edu/***Note put your uid info here***/csce4560_cybersecure.git


Pull latest changes:

git pull origin master


Create a new branch for your work:

git checkout -b feature-name


After making changes:

git add .
git commit -m "Describe your update"
git push -u origin feature-name

Then open a Merge Request in GitLab.

🔐 Security Notes

Never commit .env files or secrets

Never commit your Gmail App Password

db.sqlite3 is intentionally ignored

sent_emails/ is ignored (local email backend)

Always work inside a virtual environment


🧪 Running Management Commands

Example: load penetration services

python manage.py load_penetration_services


📄 License

This project is for academic use under CSCE 4560 – Secure E‑Commerce.
