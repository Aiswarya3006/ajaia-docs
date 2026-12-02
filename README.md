# Ajaia Docs

A lightweight collaborative document editor inspired by Google Docs.

## Features
- User authentication and registration
- Create, edit, save and reopen documents
- Rich-text editing with Quill.js
- TXT and Markdown file upload (2 MB limit)
- Share documents with Viewer and Editor permissions
- Owner-based document management
- HTML sanitization and access control

## Technology Stack
- Python 3.13
- Django 6.1
- SQLite
- HTML, CSS and JavaScript
- Quill.js
- Bleach

## Local Setup
1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\Activate.ps1`
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Start server: `python manage.py runserver`
7. Open http://127.0.0.1:8000/

## Tests
Run `python manage.py test`.

## Security
Django authentication, CSRF protection, permission checks and HTML sanitization are used. Configure production secrets and HTTPS before deployment.
