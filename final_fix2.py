import os

FILES = [
    '松鼠打卡/public/pages/habits.html',
    '松鼠打卡/public/pages/pet.html',
    '松鼠打卡/public/pages/study-plans.html',
]

REPLACEMENTS = [
    # habits.html
    (b'\xe6\xbe\xa1\xe3\x80\x81\xe6\xb4\x97\xe5\xa4?', b'\xe6\xbe\xa1\xe3\x80\x81\xe6\xb4\x97\xe5\xa4\xb4'), # 洗头
    (b'\xe8\xaf\xbe\xe6\xa1?', b'\xe8\xaf\xbe\xe6\xa1\x8c'), # 课桌
    (b'\xe8\xa1\xa3\xe6\x9f?', b'\xe8\xa1\xa3\xe6\x9f\x9c'), # 衣柜

    # pet.html
    (b'al-title">\xe7\xbb?span', b'al-title">\xe7\xbb\x99span'), # 给 (不带<)
    (b'\xe4\xb9\x9d\xe5\xb0\xbe\xe7\x8b?', b'\xe4\xb9\x9d\xe5\xb0\xbe\xe7\x8b\x90'), # 九尾狐
    (b'\xe5\x93\x88\xe5\xa3\xab\xe5\xa5?', b'\xe5\x93\x88\xe5\xa3\xab\xe5\xa5\x87'), # 哈士奇

    # study-plans.html
    (b'getFullYear()}\xe5\xb9?', b'getFullYear()}\xe5\xb9\xb4'), # 年
    (b'Month()+1}\xe6\x9c?', b'Month()+1}\xe6\x9c\x88'), # 月
    (b'\xe6\x9c\x88\xe7\xac?', b'\xe6\x9c\x88\xe7\xac\xac'), # 第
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
