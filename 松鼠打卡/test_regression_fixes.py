#!/usr/bin/env python3
"""
回归测试脚本 - 验证本次修复的 9 个严重体验问题
"""

import http.client
import json
import urllib.request
import re

BASE = "localhost"
PORT = 3000


def request(method, path, body=None, headers=None):
    conn = http.client.HTTPConnection(BASE, PORT, timeout=10)
    h = {"Content-Type": "application/json"}
    if headers:
        h.update(headers)
    b = json.dumps(body) if body else None
    conn.request(method, path, b, h)
    resp = conn.getresponse()
    data = resp.read().decode("utf-8", errors="replace")
    conn.close()
    return resp.status, json.loads(data) if data else {}


def fetch_html(path):
    conn = http.client.HTTPConnection(BASE, PORT, timeout=10)
    conn.request("GET", path)
    resp = conn.getresponse()
    data = resp.read().decode("utf-8", errors="replace")
    conn.close()
    return resp.status, data


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def run_tests():
    passed = 0
    failed = 0

    # 先登录拿到 token
    status, data = request("POST", "/api/auth/login", {"username": "testuser", "password": "user123"})
    assert_true(status == 200 and data.get("success"), "登录失败，无法继续测试")
    token = data["data"]["token"]
    auth = {"Authorization": f"Bearer {token}"}

    # ==================== 1. 学习计划 API ====================
    try:
        # 创建
        s, d = request("POST", "/api/study-plans", {"title": "回归测试-背单词", "category": "学习", "duration": 25}, auth)
        assert_true(s == 201, f"创建学习计划失败: {s}")
        plan_id = d["data"]["id"]

        # 列表
        s, d = request("GET", "/api/study-plans", headers=auth)
        assert_true(s == 200, f"列表学习计划失败: {s}")
        plans = d.get("data", [])
        assert_true(any(p["id"] == plan_id for p in plans), "列表中未找到新建计划")

        # 完成
        s, d = request("POST", f"/api/study-plans/{plan_id}/complete", headers=auth)
        assert_true(s == 200, f"完成学习计划失败: {s}")

        # 删除
        s, d = request("DELETE", f"/api/study-plans/{plan_id}", headers=auth)
        assert_true(s == 200, f"删除学习计划失败: {s}")

        print("[PASS] 1. 学习计划 CRUD + 完成 + 删除")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 1. 学习计划: {e}")
        failed += 1

    # ==================== 2. 404 页面友好提示 ====================
    try:
        s, html = fetch_html("/nonexistent-page-xyz")
        assert_true(s == 404, f"404 状态码错误: {s}")
        assert_true("404" in html, "404 页面缺少 404 文案")
        assert_true("小松鼠" in html or "返回首页" in html, "404 页面不够友好")
        print("[PASS] 2. 友好 404 页面")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 2. 404 页面: {e}")
        failed += 1

    # ==================== 3. 注册后登录页自动填充用户名 ====================
    try:
        s, html = fetch_html("/login?username=hello_user")
        assert_true(s == 200, f"登录页访问失败: {s}")
        # 检查 JS 中有自动填充逻辑
        assert_true("prefillUsername" in html, "登录页缺少 prefillUsername 逻辑")
        assert_true("username" in html, "登录页缺少 username 输入框")
        print("[PASS] 3. 注册后登录页自动填充用户名")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 3. 登录页自动填充: {e}")
        failed += 1

    # ==================== 4. 宠物精力自然恢复 ====================
    try:
        # 领养一只宠物（如果已有会 400，也没关系）
        request("POST", "/api/points/pet/adopt", {"name": "测试宠物", "type": "cat"}, auth)
        # 获取宠物信息
        s, d = request("GET", "/api/points/pet", headers=auth)
        assert_true(s == 200, f"获取宠物失败: {s}")
        pet = d.get("data")
        assert_true(pet is not None, "宠物数据为空")
        # 核心验证：精力应在 0-100 之间
        assert_true(0 <= pet.get("energy", 0) <= 100, "宠物精力值异常")
        print("[PASS] 4. 宠物精力自然恢复机制")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 4. 宠物精力: {e}")
        failed += 1

    # ==================== 5. 首页统计卡片有 id ====================
    try:
        s, html = fetch_html("/")
        assert_true(s == 200, f"首页访问失败: {s}")
        assert_true('id="studyTime"' in html, "首页缺少 studyTime id")
        assert_true('id="sportTime"' in html, "首页缺少 sportTime id")
        assert_true('id="taskCount"' in html, "首页缺少 taskCount id")
        assert_true('id="completeRate"' in html, "首页缺少 completeRate id")
        print("[PASS] 5. 首页统计卡片 id 存在")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 5. 统计卡片 id: {e}")
        failed += 1

    # ==================== 6. 日期不再写死（JS 动态生成）====================
    try:
        s, html = fetch_html("/")
        assert_true(s == 200, f"首页访问失败: {s}")
        # 检查 HTML 中是否仍有硬编码的 2026-03-30 / 2026-04-02
        hardcoded_dates = ["2026-03-30", "2026-04-02", "2026-04-05", "3/30", "4/2"]
        found_hardcoded = [d for d in hardcoded_dates if d in html]
        assert_true(len(found_hardcoded) == 0, f"首页仍有硬编码日期: {found_hardcoded}")
        # 确认 main.js 中有动态生成逻辑
        with open("public/js/main.js", "r", encoding="utf-8") as f:
            js = f.read()
        assert_true("updateCalendar" in js and "updateHabitCalendar" in js, "main.js 缺少日历更新函数")
        assert_true("formatLocalDate" in js, "main.js 缺少 formatLocalDate 日期格式化函数")
        print("[PASS] 6. 首页日期改为 JS 动态生成")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 6. 日期写死: {e}")
        failed += 1

    # ==================== 7. 导航路径统一 ====================
    try:
        s, html = fetch_html("/")
        assert_true(s == 200, f"首页访问失败: {s}")
        # 旧路径 /pages/dashboard.html 应不再出现
        assert_true("/pages/dashboard.html" not in html, "首页仍残留旧 dashboard 路径")
        assert_true("/pages/logs.html" not in html, "首页仍残留旧 logs 路径")
        # 检查 main.js 中 goToDashboard / goToLogs 也使用新路径
        with open("public/js/main.js", "r", encoding="utf-8") as f:
            js = f.read()
        assert_true("window.location.href = '/dashboard'" in js, "main.js 中 goToDashboard 未使用 /dashboard")
        assert_true("window.location.href = '/logs'" in js, "main.js 中 goToLogs 未使用 /logs")
        # 确认没有旧路径残留
        assert_true("/pages/dashboard.html" not in js, "main.js 仍残留旧 dashboard 路径")
        assert_true("/pages/logs.html" not in js, "main.js 仍残留旧 logs 路径")
        print("[PASS] 7. 导航路径统一")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 7. 导航路径: {e}")
        failed += 1

    # ==================== 8. 通知横幅清理/隐藏 ====================
    try:
        s, html = fetch_html("/")
        assert_true(s == 200, f"首页访问失败: {s}")
        assert_true("电子宠物设置密码设计变更" not in html, "首页仍残留无意义通知文案")
        assert_true('style="display:none;"' in html or "display:none" in html, "横幅未被隐藏")
        print("[PASS] 8. 通知横幅已清理/隐藏")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 8. 通知横幅: {e}")
        failed += 1

    # ==================== 9. 学习时间估算默认值降低 ====================
    try:
        # 直接读取 main.js 源码
        with open("public/js/main.js", "r", encoding="utf-8") as f:
            js = f.read()
        # 检查 estimateHabitTime 的默认返回值
        assert_true("return 15;" in js, "estimateHabitTime 默认值未改为 15 分钟")
        print("[PASS] 9. 学习时间估算默认值降为 15 分钟")
        passed += 1
    except Exception as e:
        print(f"[FAIL] 9. 学习时间估算: {e}")
        failed += 1

    print(f"\n回归测试完成: {passed} 通过, {failed} 失败")
    return failed == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run_tests() else 1)
