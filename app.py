"""
app.py – CrimeHub webapp (controller).
Each route reads the request, asks the model, and picks a template.
"""

from flask import Flask, render_template, request, redirect, url_for
from crime_db import CrimeDB
from ranking import RULES

app = Flask(__name__)
db = CrimeDB()  # Facade – the only object that talks to SQLite


@app.route("/")
def index():
    """Home: ranked list of neighbourhoods (Strategy decides the order)."""
    rule_key = request.args.get("rule", "total")
    rule = RULES.get(rule_key, RULES["total"])

    hoods = db.neighbourhoods()
    ranked = sorted(
        hoods,
        key=lambda h: rule.score(db, h),
        reverse=True,
    )
    scores = {h: rule.score(db, h) for h in ranked}

    return render_template(
        "index.html",
        ranked=ranked,
        scores=scores,
        rule_key=rule_key,
        rule_label=rule.label(),
        rules=RULES,
    )


@app.route("/neighbourhood/<name>")
def neighbourhood(name):
    """Detail page for one neighbourhood: full series + trends."""
    if name not in db.neighbourhoods():
        return f"Unknown neighbourhood: {name}", 404

    detail = db.detail_for(name)  # {crime_type: [c2016…c2025]}
    trends = {
        crime_type: db.trend(series)
        for crime_type, series in detail.items()
    }
    years = list(range(2016, 2026))

    return render_template(
        "neighbourhood.html",
        name=name,
        detail=detail,
        trends=trends,
        years=years,
    )


@app.route("/compare")
def compare():
    """Simple side-by-side of two neighbourhoods for one crime type."""
    hoods = db.neighbourhoods()
    types = db.crime_types()

    left = request.args.get("left", hoods[0] if hoods else "")
    right = request.args.get("right", hoods[1] if len(hoods) > 1 else "")
    crime = request.args.get("crime", types[0] if types else "")

    left_series = db.series_for(left, crime) if left and crime else []
    right_series = db.series_for(right, crime) if right and crime else []
    years = list(range(2016, 2026))

    return render_template(
        "compare.html",
        hoods=hoods,
        types=types,
        left=left,
        right=right,
        crime=crime,
        left_series=left_series,
        right_series=right_series,
        years=years,
    )


if __name__ == "__main__":
    app.run(debug=True)