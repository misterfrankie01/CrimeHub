# CrimeHub – Milestone 2

Neighbourhood crime trends for Vancouver (sample data 2016–2025).

CrimeHub lets you explore how different types of incidents have changed across Vancouver neighbourhoods from 2016 to 2025. You can rank neighbourhoods by different rules and compare any two side-by-side.

## Quick start (local)

```bash
# 1. Build the SQLite database from the JSON (run once)
python migrate.py

# 2. Start the Flask app
flask --app app run

# 3. Open in your browser
http://127.0.0.1:5000

## Pages to click

- Home (`/`) – ranked list of neighbourhoods. Use the dropdown to change the ranking rule.
- Neighbourhood detail – click any neighbourhood name (or go to `/neighbourhood/Kitsilano`) to see the full 10-year series and whether each crime type has gone up or down.
- Compare (`/compare`) – pick two neighbourhoods and one crime type to see them side by side.

The app runs locally for now because the data and SQLite file live on your machine. Deployment to PythonAnywhere comes later.

http://127.0.0.1:5000
