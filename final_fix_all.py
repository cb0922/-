import os

FILES = [
    '松鼠打卡/public/pages/habits.html',
    '松鼠打卡/public/pages/pet.html',
    '松鼠打卡/public/pages/study-plans.html',
]

REPLACEMENTS = [
    # ===== habits.html =====
    (b'\xe5\xa4\xa7\xe5\xa3\xb0\xe5\x96\xa7\xe5\x93?', b'\xe5\xa4\xa7\xe5\xa3\xb0\xe5\x96\xa7\xe5\x93\x97'), # 喧哗
    (b'\xe8\xa7\xa3\xe5\x86?', b'\xe8\xa7\xa3\xe5\x86\xb3'), # 解决
    (b'\xe4\xb8\xbb\xe5\x8a\xa8\xe6\xb4\x97\xe6\xbe?', b'\xe4\xb8\xbb\xe5\x8a\xa8\xe6\xb4\x97\xe6\xbe\xa1'), # 主动洗澡

    # ===== pet.html =====
    (b'al-title">\xe7\xbb?<span', b'al-title">\xe7\xbb\x99<span'), # 给 (带<)
    (b'\xf0\x9f\xa6?', b'\xf0\x9f\xa6\xae'), # 🦮 导盲犬emoji

    # ===== study-plans.html =====
    (b'\xe5\xb7\xb2\xe5\x88\xa0\xe9\x99?', b'\xe5\xb7\xb2\xe5\x88\xa0\xe9\x99\xa4'), # 已删除
    (b'\xe5\x90\x8d\xe7\xa7?', b'\xe5\x90\x8d\xe7\xa7\xb0'), # 名称
]

for fname in FILES:
    with open(fname, 'rb') as f:
        data = f.read()
    for bad, good in REPLACEMENTS:
        data = data.replace(bad, good)
    try:
        text = data.decode('utf-8')
        print(f'[OK] {fname}')
        with open(fname, 'wb') as f:
            f.write(data)
        print(f'[SAVED] {fname}')
    except Exception as e:
        print(f'[FAIL] {fname}: {e}')
        i = 0
        errors = 0
        while i < len(data) and errors < 5:
            b = data[i]
            if b < 0x80:
                i += 1
                continue
            if b & 0xE0 == 0xC0:
                length = 2
            elif b & 0xF0 == 0xE0:
                length = 3
            elif b & 0xF8 == 0xF0:
                length = 4
            else:
                print(f'  invalid start 0x{b:02x} at {i}: {data[max(0,i-10):i+10]}')
                errors += 1
                i += 1
                continue
            valid = True
            for j in range(1, length):
                if i+j >= len(data) or (data[i+j] & 0xC0) != 0x80:
                    valid = False
                    break
            if not valid:
                print(f'  broken seq at {i}: {data[max(0,i-10):i+15]}')
                errors += 1
                i += 1
            else:
                i += length
