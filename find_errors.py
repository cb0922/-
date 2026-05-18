import os

FILES = [
    '松鼠打卡/public/pages/help.html',
    '松鼠打卡/public/pages/habits.html',
    '松鼠打卡/public/pages/achievements.html',
    '松鼠打卡/public/pages/pet.html',
    '松鼠打卡/public/pages/study-plans.html',
]

REPLACEMENTS = [
    (b'\xe4\xb8\x8d\xe5\xb0\x91\xe4\xba?', b'\xe4\xb8\x8d\xe5\xb0\x91\xe4\xba\x8e'),
    (b"e\">\xe5\x91?{[\'\xe4\xb8\x80\',\'\xe4\xba?,\'", b"e\">\xe5\x91\xa8{[\'\xe4\xb8\x80\',\'\xe4\xba\x8c\',\'"),
    (b"\xe4\xba?,\'\xe4\xb8?,\'\xe5\x9b?,\'\xe4\xba?,\'\xe5\x85?,\'\xe6\x97?][",
     b"\xe4\xba\x8c,\'\xe4\xb8\x89,\'\xe5\x9b\x9b,\'\xe4\xba\x94,\'\xe5\x85\xad,\'\xe6\x97\xa5]["),
    (b'\xe8\xa1\x8c\xe4\xb8?', b'\xe8\xa1\x8c\xe4\xb8\xad'),
    (b'\xe6\x9a\x82\xe5\x81?', b'\xe6\x9a\x82\xe5\x81\x9c'),
    (b'\xe2\x9c?', b'\xe2\x9c\x85'),
    (b'\xe9\x98\x85\xe8\xaf?', b'\xe9\x98\x85\xe8\xaf\xbb'),
    (b'\xe6\xa8\xa1\xe6\x9d?', b'\xe6\xa8\xa1\xe6\x9d\xbf'),
    (b'\xe4\xb9\xa0\xe6\x83?', b'\xe4\xb9\xa0\xe6\x83\xaf'),
    (b'\xe4\xbc\x99\xe4\xbc?', b'\xe4\xbc\x99\xe4\xbc\xb4'),
    (b'\xe7\x89\xa9\xe7\xaa?', b'\xe7\x89\xa9\xe7\xaa\x9d'),
    (b'\xe7\x85\xa7\xe9\xa1?', b'\xe7\x85\xa7\xe9\xa1\xbe'),
    (b'\xe5\xae\xa0\xe7\x89?', b'\xe5\xae\xa0\xe7\x89\xa9'),
    (b'\xe4\xbd\xa0\xe3\x80?', b'\xe4\xbd\xa0\xe3\x80\x82'),
    (b'\xe8\xae\xa1\xe5\x88?', b'\xe8\xae\xa1\xe5\x88\x92'),
    (b'\xe6\x95\xb0\xe5\xad?', b'\xe6\x95\xb0\xe5\xad\xa6'),
    (b'\xe5\x90\x97\xef\xbc?', b'\xe5\x90\x97\xef\xbc\x9f'),
    (b"e\">\xe5\x91?{", b"e\">\xe5\x91\xa8{"),
    (b"| '\xe7\x94?", b"| '\xe7\x94\xa8"),
    (b'\xe8\xbd\xbd\xe4\xb8?', b'\xe8\xbd\xbd\xe4\xb8\xad'),
    (b'\xe7\x94\xa8\xe6\x88?', b'\xe7\x94\xa8\xe6\x88\xb7'),
    (b'\xe8\x8d\x90\xef\xbc?', b'\xe8\x8d\x90\xef\xbc\x89'),
    (b'\xe6\xb7\xbb\xe5\x8a?', b'\xe6\xb7\xbb\xe5\x8a\xa0'),
    (b'\xef\xbc\x89\xe3\x80?', b'\xef\xbc\x89\xe3\x80\x81'),
    (b'\xe5\x88\x86\xe3\x80?', b'\xe5\x88\x86\xe3\x80\x82'),
    (b'\xe7\x9b\x98\xe3\x80?', b'\xe7\x9b\x98\xe3\x80\x82'),
    (b'\xe9\x95\xbf\xe3\x80?', b'\xe9\x95\xbf\xe3\x80\x82'),
    (b'\xe5\x8a\xb1\xe3\x80?', b'\xe5\x8a\xb1\xe3\x80\x82'),
    (b'\xe4\xb8?', b'\xe4\xb8\xad'),
    (b'\xe6\x88?', b'\xe6\x88\xb7'),
    (b'\xe7\x94?', b'\xe7\x94\xa8'),
    (b'\xe5\x8a?', b'\xe5\x8a\xa0'),
    (b'\xef\xbc?', b'\xef\xbc\x89'),
    (b'\xe3\x80?', b'\xe3\x80\x82'),
]

for fname in FILES:
    with open(fname, 'rb') as f:
        data = f.read()
    for bad, good in REPLACEMENTS:
        data = data.replace(bad, good)
    
    try:
        text = data.decode('utf-8')
        print(f'[OK] {fname}')
    except Exception as e:
        print(f'[FAIL] {fname}: {e}')
        # 手动扫描找出非法字节
        i = 0
        errors_found = 0
        while i < len(data) and errors_found < 5:
            b = data[i]
            if b < 0x80:
                i += 1
                continue
            # multi-byte
            if b & 0xE0 == 0xC0:
                length = 2
            elif b & 0xF0 == 0xE0:
                length = 3
            elif b & 0xF8 == 0xF0:
                length = 4
            else:
                print(f'  invalid start byte 0x{b:02x} at {i}, context: {data[max(0,i-10):i+10]}')
                errors_found += 1
                i += 1
                continue
            
            valid = True
            for j in range(1, length):
                if i+j >= len(data) or (data[i+j] & 0xC0) != 0x80:
                    valid = False
                    break
            if not valid:
                print(f'  broken sequence starting at {i}: start=0x{b:02x}, context: {data[max(0,i-10):i+15]}')
                errors_found += 1
                i += 1
            else:
                i += length
