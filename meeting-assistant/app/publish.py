"""Upload one meeting for the online viewer:  python -m app.publish <meeting_id>"""
import os, sys
from . import store

def main():
    import psycopg
    from psycopg.types.json import Jsonb
    if len(sys.argv) != 2:
        print("Saved meetings:", *[f"{m['id']}  {m['title']}" for m in store.saved()], sep="\n")
        return
    m = store.load(sys.argv[1])
    with psycopg.connect(os.environ["DATABASE_URL"]) as con:
        con.execute("CREATE TABLE IF NOT EXISTS published_meetings "
                    "(id TEXT PRIMARY KEY, data JSONB)")
        con.execute("INSERT INTO published_meetings VALUES (%s, %s) "
                    "ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data", (m["id"], Jsonb(m)))
    print("Published", m["title"])

if __name__ == "__main__":
    main()
