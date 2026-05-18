import os, re

emoji_pattern = re.compile(
    '[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U000024C2-\U0001F251\U0001F900-\U0001F9FF\U0001FA00-\U0001FA6F\U00002600-\U000026FF\U00002700-\U000027BF]+'
)

found_emojis = set()
file_emojis = {}

for root, dirs, files in os.walk('松鼠打卡/public'):
    for f in files:
        if f.endswith(('.html', '.css', '.js')):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8', errors='replace') as file:
                content = file.read()
            
            emojis = set(emoji_pattern.findall(content))
            if emojis:
                file_emojis[path] = emojis
                found_emojis.update(emojis)

with open('emoji_report.txt', 'w', encoding='utf-8') as out:
    out.write('All emojis found:\n')
    for e in sorted(found_emojis, key=lambda x: (len(x), x)):
        codes = ' '.join(f'U+{ord(c):04X}' for c in e)
        out.write(f'  {e} ({codes})\n')
    
    out.write(f'\nTotal unique emojis: {len(found_emojis)}\n')
    out.write(f'Files with emojis: {len(file_emojis)}\n\n')
    
    out.write('By file:\n')
    for path, emojis in file_emojis.items():
        out.write(f'{path}:\n')
        for e in sorted(emojis, key=lambda x: (len(x), x)):
            out.write(f'  {e}\n')
        out.write('\n')

print(f'Total unique emojis: {len(found_emojis)}')
print(f'Files with emojis: {len(file_emojis)}')
