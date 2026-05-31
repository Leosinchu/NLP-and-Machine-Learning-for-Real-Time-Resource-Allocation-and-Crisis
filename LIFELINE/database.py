# database.py
# Database connection setup using Flask-SQLAlchemy

from flask_sqlalchemy import SQLAlchemy

# This db object is imported by both app.py and models.py
# It must be created here (not in app.py) to avoid circular imports
db = SQLAlchemy()
