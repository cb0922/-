with open('松鼠打卡/server/seed-data.js', 'rb') as f:
    data = f.read()

# Decode with GB18030 replacing errors
s = data.decode('gb18030', errors='replace')

with open('seed_gb18030.txt', 'w', encoding='utf-8') as out:
    out.write(s)

print('GB18030 replace decode length:', len(s))
print('Replacement chars:', s.count('\ufffd'))

keywords = ['按时起床', '每日练字', '复习今日所学', '数学练习']
for kw in keywords:
    if kw in s:
        print(f'FOUND {kw}')
    else:
        print(f'NOT FOUND {kw}')
