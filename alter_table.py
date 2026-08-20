import sqlite3

conn = sqlite3.connect('backend/workflowx.db')
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE workflows ADD COLUMN recovery_strategy VARCHAR")
except Exception as e:
    print(e)

try:
    cur.execute("ALTER TABLE workflows ADD COLUMN auto_recovery_enabled BOOLEAN")
except Exception as e:
    print(e)

conn.commit()
conn.close()
print("Done altering")
