# Architecture – Ajaia Docs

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
