from flask import Blueprint, current_app, g, jsonify, request

from db import get_connection, insert_lead
from validation import validate_lead

bp = Blueprint("api", __name__)

LABELS = ("hot", "warm", "cold")
STATUSES = ("new", "contacted", "won", "lost")
PLATFORMS = ("linkedin", "instagram", "facebook")

# Fixed SQL pieces. The user's value only ever goes in through a ? placeholder.
FILTER_SQL = {
    "label": " AND label = ?",
    "status": " AND status = ?",
    "platform": " AND platform = ?",
}


def get_db():
    """One database connection per request."""
    if "db" not in g:
        g.db = get_connection(current_app.config["DATABASE"])
    return g.db


@bp.teardown_app_request
def close_db(error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def error(messages, code):
    """Same error shape everywhere: {"errors": [...]}"""
    return jsonify(errors=messages), code


@bp.app_errorhandler(404)
def not_found(e):
    return error(["Not found."], 404)


@bp.app_errorhandler(405)
def method_not_allowed(e):
    return error(["Method not allowed."], 405)


@bp.get("/")
def home():
    return current_app.send_static_file("index.html")


@bp.get("/api/leads")
def list_leads():
    sql = "SELECT * FROM leads WHERE 1 = 1"
    params = []

    for field, piece in FILTER_SQL.items():
        value = request.args.get(field)
        if value:
            sql += piece
            params.append(value)

    q = request.args.get("q", "").strip()
    if q:
        # Make % and _ in the search text count as normal letters
        escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        like = f"%{escaped}%"
        sql += (" AND (name LIKE ? ESCAPE '\\' OR business LIKE ? ESCAPE '\\'"
                " OR post_text LIKE ? ESCAPE '\\')")
        params += [like, like, like]

    sql += " ORDER BY score DESC, id ASC"
    rows = get_db().execute(sql, params).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/api/leads")
def create_lead():
    data = request.get_json(silent=True)  # None if the JSON or Content-Type is wrong
    if data is None:
        return error(["Send valid JSON with Content-Type: application/json."], 400)

    errors = validate_lead(data)
    if errors:
        return error(errors, 400)

    conn = get_db()
    new_id = insert_lead(conn, data)  # the server works out score and label
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (new_id,)).fetchone()
    return jsonify(dict(row)), 201


@bp.patch("/api/leads/<int:lead_id>")
def update_status(lead_id):
    conn = get_db()
    found = conn.execute("SELECT id FROM leads WHERE id = ?", (lead_id,)).fetchone()
    if found is None:
        return error(["Lead not found."], 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error(["Send valid JSON like {\"status\": \"contacted\"}."], 400)

    errors = []
    extra = [key for key in data if key != "status"]
    if extra:
        errors.append("Only status can be changed. Not allowed: " + ", ".join(extra))
    if data.get("status") not in STATUSES:
        errors.append("status must be one of: new, contacted, won, lost.")
    if errors:
        return error(errors, 400)

    conn.execute("UPDATE leads SET status = ? WHERE id = ?", (data["status"], lead_id))
    conn.commit()
    row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    return jsonify(dict(row))


@bp.delete("/api/leads/<int:lead_id>")
def delete_lead(lead_id):
    conn = get_db()
    cursor = conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    if cursor.rowcount == 0:
        return error(["Lead not found."], 404)
    return "", 204


@bp.get("/api/stats")
def stats():
    conn = get_db()
    totals = conn.execute("SELECT COUNT(*) AS total, AVG(score) AS avg FROM leads").fetchone()

    by_label = {key: 0 for key in LABELS}
    for row in conn.execute("SELECT label, COUNT(*) AS n FROM leads GROUP BY label"):
        by_label[row["label"]] = row["n"]

    by_status = {key: 0 for key in STATUSES}
    for row in conn.execute("SELECT status, COUNT(*) AS n FROM leads GROUP BY status"):
        by_status[row["status"]] = row["n"]

    by_platform = {key: 0 for key in PLATFORMS}
    for row in conn.execute("SELECT platform, COUNT(*) AS n FROM leads GROUP BY platform"):
        by_platform[row["platform"]] = row["n"]

    average = round(totals["avg"], 1) if totals["avg"] is not None else 0
    return jsonify(
        total=totals["total"],
        by_label=by_label,
        by_status=by_status,
        by_platform=by_platform,
        average_score=average,
    )
