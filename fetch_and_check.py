import urllib.request

resp = urllib.request.urlopen('http://localhost:3000/', timeout=10)
data = resp.read()

# Save raw bytes
with open('source_raw.bin', 'wb') as f:
    f.write(data)

# Decode as UTF-8
s = data.decode('utf-8')

# Write to text file
with open('source_decoded.txt', 'w', encoding='utf-8') as f:
    f.write(s)

# Find title
idx = s.find('<title>')
end = s.find('</title>', idx)
print('Title:', repr(s[idx+7:end]))

# Count replacement chars
print('U+FFFD count:', s.count('\ufffd'))

# Search for purple block indicators (common tofu/replacement chars)
forbidden = []
for ch in s:
    cp = ord(ch)
    if cp == 0xFFFD or (0xE000 <= cp <= 0xF8FF) or (cp >= 0xF0000):
        forbidden.append(ch)

print('Suspicious chars count:', len(forbidden))
