# Lifeline: Disaster Management Dashboard

My MCA capstone project. A web app for disaster reporting and resource coordination.

## What it does
- Accepts disaster reports and stores them in PostgreSQL
- Sorts reports into Rescue, Medical, Water, Food, Shelter or Other using keywords
- Gives each report a priority score from 1 to 5
- Includes a spaCy script (nlp.py) that pulls place names from reports
- Shows reports and category counts on a dashboard with a Leaflet.js map

## Tech used
Python, Flask, PostgreSQL, SQLAlchemy, spaCy, Leaflet.js, HTML, JavaScript