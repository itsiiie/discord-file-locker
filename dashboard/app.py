from flask import Flask, render_template, request
import sqlite3
import os

DB_PATH = "../metadata/files.db"

app = Flask(__name__)


def get_files(channel=None):
    if not os.path.exists(DB_PATH):
        return []

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if channel:
        cur.execute(
            "SELECT * FROM files WHERE channel = ? ORDER BY uploaded_at DESC",
            (channel,)
        )
    else:
        cur.execute(
            "SELECT * FROM files ORDER BY uploaded_at DESC"
        )

    rows = cur.fetchall()
    conn.close()
    return rows


@app.route("/")
def index():
    channel = request.args.get("channel")
    files = get_files(channel)
    return render_template("index.html", files=files, channel=channel)


if __name__ == "__main__":
    app.run(debug=True)
