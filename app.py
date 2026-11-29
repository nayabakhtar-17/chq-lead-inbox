import json
import os

import click
from flask import Flask

from db import get_connection, init_db, insert_lead
from routes import bp
from validation import validate_lead


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = os.path.join(app.root_path, "leads.db")
    if test_config:
        app.config.update(test_config)  # tests pass a temporary database here

    conn = get_connection(app.config["DATABASE"])
    init_db(conn)  # make sure the table exists
    conn.close()
    app.register_blueprint(bp)  # the /api routes live in routes.py

    @app.cli.command("seed")
    def seed():
        """Empty the leads table and load leads-seed.json."""
        conn = get_connection(app.config["DATABASE"])
        init_db(conn)
        conn.execute("DELETE FROM leads")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'leads'")  # ids start from 1 again
        conn.commit()

        seed_path = os.path.join(app.root_path, "leads-seed.json")
        with open(seed_path, encoding="utf-8") as f:
            leads = json.load(f)

        saved = 0
        skipped = 0
        for number, lead in enumerate(leads, start=1):
            errors = validate_lead(lead)
            if errors:
                skipped += 1
                who = lead.get("name") if isinstance(lead, dict) else None
                click.echo(f"Skipped row {number} ({who!r}): " + " ".join(errors))
            else:
                insert_lead(conn, lead)
                saved += 1
        conn.close()
        click.echo(f"{saved} saved, {skipped} skipped")

    return app
