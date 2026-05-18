import os
import re

def scan_all():
    for root, dirs, files in os.walk('松鼠打卡/public'):
        for f in files:
            if f.endswith(('.html', '.css', '.js')):
                path = os.path.join(root, f)
                with open(path, 'r', encoding='utf-8', errors='replace') as file:
                    content = file.read()
                count = content.count('\ufffd')
                if count > 0:
                    print(f'FOUND U+FFFD in {path}: {count}')
                    for m in re.finditer(r'.{0,20}\ufffd.{0,20}', content):
                        print('  ', repr(m.group()))
                else:
                    print(f'OK: {path}')

if __name__ == '__main__':
    scan_all()
