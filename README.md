# CrimeHub – Milestone 2

Neighbourhood crime trends for Vancouver (sample data 2016–2025).

## Quick start (local)

```bash
# 1. Build the SQLite database from the JSON (run once)
python migrate.py

# 2. Start the Flask app
flask --app app run

# 3. Open in your browser
http://127.0.0.1:5000