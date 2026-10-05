import sqlite3

conn = sqlite3.connect('/app/backend/data/documents.db')
cursor = conn.cursor()

# Assign any unlinked documents to user-9e47bb6ac99e
cursor.execute("UPDATE documents SET user_id = 'user-9e47bb6ac99e' WHERE user_id IS NULL OR user_id = ''")
conn.commit()
print("Updated rows:", conn.total_changes)

cursor.execute("SELECT id, filename, user_id, created_at FROM documents ORDER BY created_at DESC")
rows = cursor.fetchall()
print(f"Total documents now: {len(rows)}")
for r in rows:
    print(r)

conn.close()
