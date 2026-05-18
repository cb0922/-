#!/usr/bin/env python3
import http.client
import json
import uuid

conn = http.client.HTTPConnection('localhost', 3000)

# 1. 注册新用户
username = f'pm_test_{uuid.uuid4().hex[:6]}'
body = json.dumps({'username': username, 'password': 'test123', 'nickname': '产品经理测试'})
conn.request('POST', '/api/auth/register', body, {'Content-Type': 'application/json'})
r = conn.getresponse()
register = json.loads(r.read())
print('=== 1. 注册 ===')
print(json.dumps(register, ensure_ascii=False, indent=2))

# 2. 登录
body = json.dumps({'username': username, 'password': 'test123'})
conn.request('POST', '/api/auth/login', body, {'Content-Type': 'application/json'})
r = conn.getresponse()
login = json.loads(r.read())
token = login['data']['token']
headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
print('\n=== 2. 登录 ===')
print(f"用户: {login['data']['user']['nickname']}, token获取成功")

# 3. 获取用户信息
conn.request('GET', '/api/auth/profile', headers=headers)
r = conn.getresponse()
profile = json.loads(r.read())
print('\n=== 3. 用户信息 ===')
print(json.dumps(profile['data'], ensure_ascii=False, indent=2))

# 4. 创建习惯
body = json.dumps({'name': '每日阅读30分钟', 'description': '养成阅读习惯', 'icon': 'book', 'color': '#3B82F6', 'habit_type': 'daily_once', 'points': 5})
conn.request('POST', '/api/habits', body, headers=headers)
r = conn.getresponse()
habit = json.loads(r.read())
habit_id = habit['data']['id']
print('\n=== 4. 创建习惯 ===')
print(f"习惯ID: {habit_id}, 名称: {habit['data']['name']}")

# 5. 获取习惯列表
conn.request('GET', '/api/habits', headers=headers)
r = conn.getresponse()
habits = json.loads(r.read())
print('\n=== 5. 习惯列表 ===')
print(f"共 {len(habits['data']['list'])} 个习惯")

# 6. 打卡
body = json.dumps({'habit_id': habit_id, 'note': '今天读了一章'})
conn.request('POST', '/api/checkins', body, headers=headers)
r = conn.getresponse()
checkin = json.loads(r.read())
print('\n=== 6. 打卡 ===')
print(json.dumps(checkin, ensure_ascii=False, indent=2))

# 7. 仪表盘数据
conn.request('GET', '/api/analytics/dashboard', headers=headers)
r = conn.getresponse()
dashboard = json.loads(r.read())
print('\n=== 7. 仪表盘 ===')
data = dashboard.get('data', {})
print(f"今日完成: {data.get('today', {})}, 活跃习惯: {data.get('active_habits')}")

# 8. 积分概览
conn.request('GET', '/api/points/overview', headers=headers)
r = conn.getresponse()
points = json.loads(r.read())
print('\n=== 8. 积分概览 ===')
print(json.dumps(points['data'], ensure_ascii=False, indent=2))

# 9. 成就列表
conn.request('GET', '/api/points/achievements', headers=headers)
r = conn.getresponse()
achievements = json.loads(r.read())
print('\n=== 9. 成就列表 ===')
print(f"共 {len(achievements['data'])} 个成就")
for a in achievements['data'][:5]:
    print(f"  - {a['name']}: 解锁={bool(a['unlocked'])}, 领取={bool(a['claimed'])}")

# 10. 领养宠物
body = json.dumps({'name': '小花', 'type': 'cat'})
conn.request('POST', '/api/points/pet/adopt', body, headers=headers)
r = conn.getresponse()
pet = json.loads(r.read())
print('\n=== 10. 领养宠物 ===')
if pet.get('success'):
    print(f"领养成功: {pet['data']['name']} ({pet['data']['type']})")
else:
    print(f"领养结果: {pet.get('message')}")

# 11. 喂食宠物
conn.request('POST', '/api/points/pet/feed', headers=headers)
r = conn.getresponse()
feed = json.loads(r.read())
print('\n=== 11. 喂食宠物 ===')
print(json.dumps(feed, ensure_ascii=False, indent=2))

# 12. 系统日志
conn.request('GET', '/api/logs/system', headers=headers)
r = conn.getresponse()
logs = json.loads(r.read())
print('\n=== 12. 系统日志 ===')
print(f"共 {logs['data']['pagination']['total']} 条日志")

# 13. 创建愿望
body = json.dumps({'title': '买一本新书', 'description': '想要买科幻小说', 'cost': 30})
conn.request('POST', '/api/points/wishes', body, headers=headers)
r = conn.getresponse()
wish = json.loads(r.read())
print('\n=== 13. 创建愿望 ===')
print(json.dumps(wish, ensure_ascii=False, indent=2))

# 14. 再次查看积分（确认变动）
conn.request('GET', '/api/points/overview', headers=headers)
r = conn.getresponse()
points2 = json.loads(r.read())
print('\n=== 14. 积分变动确认 ===')
print(f"之前: {points['data']['balance']}, 现在: {points2['data']['balance']}")

conn.close()
