import sqlite3

conn = sqlite3.connect('松鼠打卡/server/database.sqlite')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

total_bad = 0
for table in tables:
    table_name = table[0]
    if table_name.startswith('sqlite_'):
        continue
    cursor.execute(f'SELECT * FROM {table_name}')
    rows = cursor.fetchall()
    for row in rows:
        for val in row:
            if isinstance(val, str) and '\ufffd' in val:
                total_bad += 1
                break

print(f'Total records with U+FFFD in database: {total_bad}')
conn.close()
