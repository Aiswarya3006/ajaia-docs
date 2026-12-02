from pathlib import Path

files = {
"README.md": """# Ajaia Docs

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
3. Activate it: `venv\\Scripts\\Activate.ps1`
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Start server: `python manage.py runserver`
7. Open http://127.0.0.1:8000/

## Tests
Run `python manage.py test`.

## Security
Django authentication, CSRF protection, permission checks and HTML sanitization are used. Configure production secrets and HTTPS before deployment.
""",

"ARCHITECTURE.md": """# Architecture – Ajaia Docs

## Overview
Ajaia Docs follows a Django Model-View-Template architecture.

## Components
- Presentation: HTML, CSS, JavaScript and Quill rich-text editor.
- Application: Django views handle authentication, document operations, uploads and sharing.
- Data: Django ORM with SQLite for local persistence.
- Security: Authentication, ownership checks, Viewer/Editor role checks, CSRF protection and Bleach sanitization.

## Data Models
### Document
Stores title, content, owner, creation timestamp and update timestamp.

### DocumentShare
Connects a document to a user and stores the assigned Viewer or Editor role.

## Access Rules
- Owner: full document control.
- Editor: may update document content.
- Viewer: read-only access.
- Unshared users: denied access.

## Upload Handling
TXT and Markdown files are accepted, limited to 2 MB and decoded as UTF-8.

## Production Considerations
Use PostgreSQL or another managed persistent database, environment-based secrets, HTTPS, secure cookies, backups and persistent media storage in production.
""",

"AI_WORKFLOW.md": """# AI Workflow – Ajaia Docs

## AI-assisted development
AI assistance was used during planning, implementation guidance, debugging and documentation.

## Development workflow
1. Break the assignment into authentication, document management, rich-text editing, uploads and collaboration.
2. Create the Django project and application structure.
3. Implement database models and migrations.
4. Develop views, templates and access-control checks.
5. Integrate the Quill rich-text editor.
6. Add upload validation and HTML sanitization.
7. Run Django system checks and automated tests.
8. Manually verify registration, saving, sharing and permissions.
9. Prepare deployment and submission documentation.

## Human verification
Generated code and recommendations must be reviewed and tested. Automated test results and manual browser checks should be recorded accurately.

## Limitations
AI assistance does not replace security review, production deployment validation or real-user testing.
""",

"SUBMISSION.md": """# Ajaia Docs – Assignment Submission

## Project
Ajaia Docs – Collaborative Document Editor

## Description
A lightweight web application for creating, editing, saving, uploading and sharing documents with Viewer and Editor permissions.

## Technology
Python, Django, SQLite, HTML, CSS, JavaScript and Quill.js.

## Verification
- Django system check: passed.
- Automated tests: 3 passed.
- Manual document creation and saving: tested.
- Manual sharing: access update observed.
- Registration, Viewer and Editor workflows: verify before final submission.

## Links
- Live application: [Add deployed URL]
- Walkthrough video: [Add public video URL]
- Source repository: [Add repository URL]
- Drive folder: [Add public Drive folder URL]

## Final Notes
Replace all placeholders with verified links before submission. Do not claim deployment or tests that have not been completed.
"""
}

for name, content in files.items():
    Path(name).write_text(content, encoding="utf-8")

Path("Procfile").write_text("web: gunicorn config.wsgi:application\n", encoding="utf-8")
print("Created README.md, ARCHITECTURE.md, AI_WORKFLOW.md, SUBMISSION.md and Procfile")
