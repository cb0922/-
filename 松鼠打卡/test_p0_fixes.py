#!/usr/bin/env python3
"""P0 优化点专项验证脚本"""
import http.client, sys

BASE, PORT = 'localhost', 3000

def fetch(path):
    c = http.client.HTTPConnection(BASE, PORT, timeout=10)
    c.request('GET', path)
    r = c.getresponse()
    d = r.read().decode('utf-8', errors='replace')
    c.close()
    return r.status, d

def read_file(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        return f.read()

def main():
    issues = []

    # 1. 首页 HTML 检查
    s, html = fetch('/')
    if 'id="studyPlanModal"' not in html:
        issues.append('首页缺少 studyPlanModal')
    if 'id="studyPlanTitle"' not in html:
        issues.append('首页缺少 studyPlanTitle 输入框')
    if 'id="studyPlanCategory"' not in html:
        issues.append('首页缺少 studyPlanCategory 选择框')
    if 'id="studyPlanDuration"' not in html:
        issues.append('首页缺少 studyPlanDuration 输入框')
    if 'saveStudyPlanFromModal()' not in html:
        issues.append('首页 modal 保存按钮未绑定 saveStudyPlanFromModal')

    # 2. 日历默认文本检查
    if '>2026年4月第14周<' in html:
        issues.append('学习计划日历仍有硬编码日期 2026年4月第14周')
    if '>2026年4月第1周<' in html:
        issues.append('行为习惯日历仍有硬编码日期 2026年4月第1周')
    if '>加载中...<' not in html:
        issues.append('日历默认文本未改为 加载中...')

    # 3. 路由统一检查（各页面）
    pages = [
        'public/index.html',
        'public/pages/habits.html',
        'public/pages/dashboard.html',
        'public/pages/pet.html',
        'public/pages/achievements.html',
        'public/pages/logs.html',
        'public/pages/help.html',
        'public/pages/study-plans.html',
    ]
    old_paths = ['/pages/study-plans.html', '/pages/habits.html', '/pages/dashboard.html', '/pages/pet.html', '/pages/achievements.html', '/pages/logs.html', '/pages/help.html']
    for file in pages:
        try:
            content = read_file(file)
        except Exception as e:
            issues.append('无法读取 ' + file + ': ' + str(e))
            continue
        for old in old_paths:
            if old in content:
                issues.append(file + ' 仍包含旧路径 ' + old)

    # 4. api.js 移动端 tab bar 检查
    api_js = read_file('public/js/api.js')
    if '/pages/habits.html' in api_js or '/pages/dashboard.html' in api_js or '/pages/pet.html' in api_js:
        issues.append('api.js 移动端 tab bar 仍使用旧路径')

    # 5. main.js 逻辑检查
    main_js = read_file('public/js/main.js')
    if 'localStorage.getItem("studyPlans")' in main_js:
        issues.append('main.js 仍从 localStorage 读取 studyPlans')
    if 'localStorage.setItem("studyPlans"' in main_js:
        issues.append('main.js 仍向 localStorage 写入 studyPlans')
    if 'updateStatCard("连续打卡"' in main_js:
        issues.append('main.js loadUserInfo 中仍有无效的连续打卡 updateStatCard 调用')
    if 'updateStatCard("累计完成"' in main_js:
        issues.append('main.js loadUserInfo 中仍有无效的累计完成 updateStatCard 调用')
    if 'await loadStudyPlans();' not in main_js:
        issues.append('main.js DOMContentLoaded 中缺少 await loadStudyPlans()')
    if 'API.studyPlans.getList(' not in main_js:
        issues.append('main.js 未调用 API.studyPlans.getList()')
    if 'API.studyPlans.create(' not in main_js:
        issues.append('main.js 未调用 API.studyPlans.create()')
    if 'API.studyPlans.complete(' not in main_js:
        issues.append('main.js 未调用 API.studyPlans.complete()')
    if 'API.studyPlans.delete(' not in main_js:
        issues.append('main.js 未调用 API.studyPlans.delete()')
    # 检查 calculateTodayStats 是否包含学习计划累加
    if 'studyPlans.forEach(plan => {' not in main_js or 'plan.today_task' not in main_js:
        issues.append('main.js calculateTodayStats 未将学习计划时长累加到学习时间')

    # 6. study-plans.html 自身路由检查
    sp_html = read_file('public/pages/study-plans.html')
    if '/pages/study-plans.html' in sp_html:
        issues.append('study-plans.html 页面内部仍有旧路径 /pages/study-plans.html')

    if issues:
        print('发现以下问题：')
        for i in issues:
            print('  -', i)
        sys.exit(1)
    else:
        print('所有 P0 优化点静态检查通过！')

if __name__ == '__main__':
    main()
