import sqlite3
conn = sqlite3.connect('data/godot_assistant.db')
c = conn.cursor()
c.execute("SELECT username, hashed_password FROM users WHERE role='admin'")
for row in c.fetchall():
    print(f"username={row[0]}, hash={row[1][:30]}...")
conn.close()
