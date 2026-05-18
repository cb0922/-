#!/usr/bin/env python3
"""P0 优化端到端 API 测试"""
import http.client, json, sys

BASE, PORT = 'localhost', 3000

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


def main():
    issues = []

    # 登录
    s, d = request("POST", "/api/auth/login", {"username": "testuser", "password": "user123"})
    if s != 200 or not d.get("success"):
        print("登录失败，无法继续测试")
        sys.exit(1)
    token = d["data"]["token"]
    auth = {"Authorization": f"Bearer {token}"}

    # 清理可能残留的计划
    s, d = request("GET", "/api/study-plans", headers=auth)
    if s == 200:
        for p in d.get("data", []):
            request("DELETE", f"/api/study-plans/{p['id']}", headers=auth)

    # 1. 创建学习计划
    s, d = request("POST", "/api/study-plans", {"title": "E2E-测试计划", "category": "学习", "duration": 30}, auth)
    if s != 201:
        issues.append(f"创建计划失败: {s} {d}")
    else:
        plan_id = d["data"]["id"]

        # 2. 列表确认
        s, d = request("GET", "/api/study-plans", headers=auth)
        plans = d.get("data", [])
        if not any(p["id"] == plan_id for p in plans):
            issues.append("列表中未找到新建计划")

        # 3. 完成计划
        s, d = request("POST", f"/api/study-plans/{plan_id}/complete", headers=auth)
        if s != 200:
            issues.append(f"完成计划失败: {s} {d}")
        else:
            # 确认完成后状态
            s, d = request("GET", "/api/study-plans", headers=auth)
            plan = next((p for p in d.get("data", []) if p["id"] == plan_id), None)
            if not plan or plan.get("today_task", {}).get("status") != "completed":
                issues.append("完成计划后 today_task 状态未更新为 completed")

        # 4. 删除计划
        s, d = request("DELETE", f"/api/study-plans/{plan_id}", headers=auth)
        if s != 200:
            issues.append(f"删除计划失败: {s} {d}")
        else:
            s, d = request("GET", "/api/study-plans", headers=auth)
            if any(p["id"] == plan_id for p in d.get("data", [])):
                issues.append("删除后计划仍存在于列表")

    if issues:
        print("端到端测试发现以下问题：")
        for i in issues:
            print("  -", i)
        sys.exit(1)
    else:
        print("端到端 API 测试通过！")


if __name__ == '__main__':
    main()
