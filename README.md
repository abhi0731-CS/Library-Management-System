# Library Management System

## Overview
A web-based **Library Management System** developed using **Python (Flask)**, **PostgreSQL**, HTML, and CSS. The system allows librarians to manage books through a simple interface.

## Features
- View all books
- Add new books
- Search books using keyword, fuzzy matching, and synonym support
- Update book quantity
- Delete book records
- Flash messages for validation and success/error notifications

## Technology Stack
- Python 3
- Flask
- PostgreSQL
- psycopg2
- HTML (Jinja2 Templates)
- CSS

## Project Structure
```
main.py
templates/
├── base.html
├── index.html
├── add.html
├── search.html
└── manage.html
```

## Database
Table: **books**

Fields:
- book_id
- title
- author
- category
- publisher
- isbn
- quantity
- shelf_no

## Installation
1. Install Python packages:
```bash
pip install flask psycopg2
```
2. Create PostgreSQL database `library_management`.
3. Create the `books` table.
4. Update database credentials in `main.py`.
5. Run:
```bash
python main.py
```

## Future Enhancements
- User authentication
- Book issue/return
- Barcode support
- Reports and analytics
