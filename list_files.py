import sqlite3
import argparse
import os
import webbrowser

DB_PATH = "metadata/files.db"


def get_connection():
    if not os.path.exists(DB_PATH):
        print("❌ Database not found. No files indexed yet.")
        exit(1)
    return sqlite3.connect(DB_PATH)


def list_files(channel=None):
    conn = get_connection()
    cur = conn.cursor()

    if channel:
        cur.execute(
            "SELECT id, filename, channel, uploaded_at FROM files WHERE channel = ? ORDER BY uploaded_at DESC",
            (channel,)
        )
    else:
        cur.execute(
            "SELECT id, filename, channel, uploaded_at FROM files ORDER BY uploaded_at DESC"
        )

    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No files found.")
        return

    print("\nID | Channel     | Uploaded At        | Filename")
    print("-" * 70)
    for r in rows:
        print(f"{r[0]:<3}| {r[2]:<11}| {r[3][:19]} | {r[1]}")


def open_file(file_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT discord_url, filename FROM files WHERE id = ?",
        (file_id,)
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        print("❌ File ID not found.")
        return

    url, filename = row
    print(f"🔗 Opening {filename}")
    webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description="Discord File Locker - CLI")
    sub = parser.add_subparsers(dest="command")

    list_cmd = sub.add_parser("list", help="List stored files")
    list_cmd.add_argument(
        "--channel",
        choices=["images", "documents", "archives", "others"],
        help="Filter by channel"
    )

    open_cmd = sub.add_parser("open", help="Open a stored file")
    open_cmd.add_argument("id", type=int, help="File ID")

    args = parser.parse_args()

    if args.command == "list":
        list_files(args.channel)
    elif args.command == "open":
        open_file(args.id)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
