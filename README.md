# College Website

A college website built with Python (Flask) and SQLite.

**Live demo:** https://tanuu110522.pythonanywhere.com

## Features
- Home, About, Courses, Notices and Contact pages
- Contact form that saves messages to a database
- Admin login with hashed password and session
- Admin panel to add and delete courses, notices and students
- Student search by roll number or name

## Tech Stack
Python, Flask, SQLite, HTML, CSS, Jinja2

## Run Locally
1. Install Flask: `pip install -r requirements.txt`
2. Run: `python app.py`
3. Open: http://127.0.0.1:5000

## Admin Login
Set `SECRET_KEY` and `ADMIN_PASSWORD` as environment variables.
The defaults are for local testing only.

## Author
Tanishk Lalwani
