#!/usr/bin/env python3
"""
扩展功能测试脚本 - 测试页面访问和新增API功能
"""

import http.client
import json
import sys
import urllib.request

BASE_URL = "localhost"
BASE_PORT = 3000

class TestRunner:
    def __init__(self):
        self.token = None
        self.passed = 0
        self.failed = 0
        
    def test(self, name, func):
        """运行单个测试"""
        print(f"\n[TEST] {name}")
        try:
            func()
            self.passed += 1
            print(f"  [PASS] [OK]")
        except AssertionError as e:
            self.failed += 1
            print(f"  [FAIL] [NG] {e}")
        except Exception as e:
            self.failed += 1
            print(f"  [ERROR] [NG] {e}")
    
    def assert_true(self, condition, message=""):
        if not condition:
            raise AssertionError(message)
    
    def assert_equal(self, a, b, message=""):
        if a != b:
            raise AssertionError(f"{message} Expected {b}, got {a}")
    
    def assert_in(self, a, b, message=""):
        if a not in b:
            raise AssertionError(f"{message} Expected {a} in {b}")

    def auth_headers(self):
        return {'Authorization': f'Bearer {self.token}'} if self.token else {}

def make_request(method, path, body=None, headers=None):
    """发送HTTP请求"""
    try:
        conn = http.client.HTTPConnection(BASE_URL, BASE_PORT)
        default_headers = {'Content-Type': 'application/json'}
        if headers:
            default_headers.update(headers)
        
        if body and isinstance(body, dict):
            body = json.dumps(body)
        
        conn.request(method, path, body, default_headers)
        response = conn.getresponse()
        data = response.read().decode('utf-8')
        conn.close()
        
        return response.status, json.loads(data) if data else {}
    except Exception as e:
        print(f"  ERROR: {e}")
        return None, {}

def fetch_page(path):
    """获取页面HTML"""
    try:
        conn = http.client.HTTPConnection(BASE_URL, BASE_PORT)
        conn.request("GET", path)
        response = conn.getresponse()
        data = response.read().decode('utf-8')
        conn.close()
        return response.status, data
    except Exception as e:
        return None, str(e)

def test_page_access(runner, path, expected_status=200, check_text=None):
    """测试页面可访问性"""
    status, data = fetch_page(path)
    runner.assert_equal(status, expected_status, f"Page {path}")
    if check_text:
        runner.assert_true(check_text in data, f"Page {path} should contain '{check_text}'")

# ============ 页面访问测试 ============

def test_index_page(runner):
    test_page_access(runner, "/", 200, "松鼠打卡")

def test_login_page(runner):
    test_page_access(runner, "/login", 200, "登录")

def test_register_page(runner):
    test_page_access(runner, "/register", 200, "注册")

def test_dashboard_page(runner):
    test_page_access(runner, "/dashboard", 200, "dashboard")

def test_logs_page(runner):
    test_page_access(runner, "/logs", 200, "logs")

def test_habits_page(runner):
    test_page_access(runner, "/habits", 200, "habits")

def test_achievements_page(runner):
    test_page_access(runner, "/achievements", 200, "achievements")

def test_pet_page(runner):
    test_page_access(runner, "/pet", 200, "pet")

def test_study_plans_page(runner):
    test_page_access(runner, "/study-plans", 200, "study-plans")

def test_help_page(runner):
    test_page_access(runner, "/help", 200, "help")

def test_404_page(runner):
    status, data = fetch_page("/nonexistent-page")
    runner.assert_equal(status, 404)

# ============ 认证测试 ============

def test_login(runner):
    status, data = make_request("POST", "/api/auth/login", {
        "username": "testuser",
        "password": "user123"
    })
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Login should succeed")
    runner.assert_true("token" in data.get("data", {}), "Should return token")
    runner.token = data["data"]["token"]

def test_unauthorized_access(runner):
    status, data = make_request("GET", "/api/auth/profile")
    runner.assert_equal(status, 401)

def test_get_profile(runner):
    status, data = make_request("GET", "/api/auth/profile", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get profile should succeed")

# ============ 积分/成就/愿望/宠物测试 ============

def test_points_overview(runner):
    status, data = make_request("GET", "/api/points/overview", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get points overview should succeed")
    runner.assert_true("data" in data, "Should return data")

def test_points_history(runner):
    status, data = make_request("GET", "/api/points/history", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get points history should succeed")

def test_achievements_list(runner):
    status, data = make_request("GET", "/api/points/achievements", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get achievements should succeed")

def test_wishes_crud(runner):
    # 创建愿望
    status, data = make_request("POST", "/api/points/wishes", {
        "title": "测试愿望",
        "description": "这是一个测试愿望",
        "cost": 10
    }, headers=runner.auth_headers())
    runner.assert_equal(status, 201)
    runner.assert_true(data.get("success"), "Create wish should succeed")
    wish_id = data.get("data", {}).get("id")
    
    # 获取愿望列表
    status, data = make_request("GET", "/api/points/wishes", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    
    # 更新愿望
    status, data = make_request("PUT", f"/api/points/wishes/{wish_id}", {
        "title": "更新后的愿望",
        "cost": 15
    }, headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Update wish should succeed")
    
    # 删除愿望
    status, data = make_request("DELETE", f"/api/points/wishes/{wish_id}", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Delete wish should succeed")

def test_pet_system(runner):
    # 获取宠物（可能没有）
    status, data = make_request("GET", "/api/points/pet", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get pet should succeed")
    
    # 如果有宠物则测试互动，没有则领养
    pet = data.get("data")
    if not pet:
        status, data = make_request("POST", "/api/points/pet/adopt", {
            "name": "测试宠物",
            "type": "cat"
        }, headers=runner.auth_headers())
        if status == 400:
            print("  INFO: Pet already exists or other issue, skipping adopt")
            return
        runner.assert_equal(status, 201)
        runner.assert_true(data.get("success"), "Adopt pet should succeed")
        pet = data.get("data")
    
    if pet:
        # 喂食
        status, data = make_request("POST", "/api/points/pet/feed", headers=runner.auth_headers())
        # 可能积分不足或已饱，接受200和400
        runner.assert_true(status in [200, 400], "Feed pet should return 200 or 400")
        
        # 玩耍
        status, data = make_request("POST", "/api/points/pet/play", headers=runner.auth_headers())
        runner.assert_true(status in [200, 400], "Play pet should return 200 or 400")
        
        # 清洁
        status, data = make_request("POST", "/api/points/pet/clean", headers=runner.auth_headers())
        runner.assert_equal(status, 200)

# ============ 数据分析测试 ============

def test_analytics_habits(runner):
    status, data = make_request("GET", "/api/analytics/habits", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get analytics habits should succeed")

def test_analytics_trends(runner):
    status, data = make_request("GET", "/api/analytics/trends", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get analytics trends should succeed")

def test_analytics_points(runner):
    status, data = make_request("GET", "/api/analytics/points", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get analytics points should succeed")

# ============ 日志测试 ============

def test_login_logs(runner):
    status, data = make_request("GET", "/api/logs/login", headers=runner.auth_headers())
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Get login logs should succeed")

def test_logs_stats_admin_only(runner):
    """日志统计需要管理员权限"""
    status, data = make_request("GET", "/api/logs/stats", headers=runner.auth_headers())
    runner.assert_equal(status, 403, "Normal user should get 403 for logs stats")

def test_admin_logs_stats(runner):
    """管理员可以访问日志统计"""
    # 管理员登录
    status, data = make_request("POST", "/api/auth/login", {
        "username": "admin",
        "password": "admin123"
    })
    runner.assert_equal(status, 200)
    admin_token = data.get("data", {}).get("token")
    
    status, data = make_request("GET", "/api/logs/stats", headers={'Authorization': f'Bearer {admin_token}'})
    runner.assert_equal(status, 200)
    runner.assert_true(data.get("success"), "Admin should access logs stats")

# ============ 运行测试 ============

def main():
    print("=" * 60)
    print("  松鼠打卡 - 扩展功能测试")
    print("=" * 60)
    
    runner = TestRunner()
    
    # 页面访问测试
    print("\n--- 页面访问测试 ---")
    runner.test("Index Page", lambda: test_index_page(runner))
    runner.test("Login Page", lambda: test_login_page(runner))
    runner.test("Register Page", lambda: test_register_page(runner))
    runner.test("Dashboard Page", lambda: test_dashboard_page(runner))
    runner.test("Logs Page", lambda: test_logs_page(runner))
    runner.test("Habits Page", lambda: test_habits_page(runner))
    runner.test("Achievements Page", lambda: test_achievements_page(runner))
    runner.test("Pet Page", lambda: test_pet_page(runner))
    runner.test("Study Plans Page", lambda: test_study_plans_page(runner))
    runner.test("Help Page", lambda: test_help_page(runner))
    runner.test("404 Page", lambda: test_404_page(runner))
    
    # 认证测试
    print("\n--- 认证测试 ---")
    runner.test("Unauthorized Access", lambda: test_unauthorized_access(runner))
    runner.test("Login", lambda: test_login(runner))
    runner.test("Get Profile", lambda: test_get_profile(runner))
    
    # 积分/成就/愿望/宠物测试
    print("\n--- 积分/成就/愿望/宠物测试 ---")
    runner.test("Points Overview", lambda: test_points_overview(runner))
    runner.test("Points History", lambda: test_points_history(runner))
    runner.test("Achievements List", lambda: test_achievements_list(runner))
    runner.test("Wishes CRUD", lambda: test_wishes_crud(runner))
    runner.test("Pet System", lambda: test_pet_system(runner))
    
    # 数据分析测试
    print("\n--- 数据分析测试 ---")
    runner.test("Analytics Habits", lambda: test_analytics_habits(runner))
    runner.test("Analytics Trends", lambda: test_analytics_trends(runner))
    runner.test("Analytics Points", lambda: test_analytics_points(runner))
    
    # 日志测试
    print("\n--- 日志测试 ---")
    runner.test("Login Logs", lambda: test_login_logs(runner))
    runner.test("Logs Stats - Admin Only", lambda: test_logs_stats_admin_only(runner))
    runner.test("Logs Stats - Admin Access", lambda: test_admin_logs_stats(runner))
    
    # 打印结果
    print("\n" + "=" * 60)
    print(f"  测试完成: {runner.passed} 通过, {runner.failed} 失败")
    print("=" * 60)
    
    return runner.failed == 0

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
