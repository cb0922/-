import urllib.request

resp = urllib.request.urlopen('http://localhost:3000/', timeout=10)
data = resp.read()

with open('source_bytes.bin', 'wb') as f:
    f.write(data)

print('Fetched bytes:', len(data))
print('First 20 bytes hex:', data[:20].hex())

# Check BOM
if data[:2] == b'\xff\xfe':
    print('BOM: UTF-16 LE')
elif data[:2] == b'\xfe\xff':
    print('BOM: UTF-16 BE')
elif data[:3] == b'\xef\xbb\xbf':
    print('BOM: UTF-8')
else:
    print('No BOM')

# Try decode as UTF-8
if data[:3] != b'\xef\xbb\xbf':
    sample = data[:200]
else:
    sample = data[3:200]

try:
    s = sample.decode('utf-8')
    print('UTF-8 decode OK')
    print(s[:200])
except Exception as e:
    print('UTF-8 decode failed:', e)
