# -*- coding: utf-8 -*-
"""
问题反馈功能测试
测试反馈提交、列表、管理员回复等 API 端点
"""

import httpx
import sys
import uuid

API_BASE = "http://localhost:8000/api"
ADMIN_USER = {"username": "admin", "password": "admin123"}

# ============ 全局 fixtures（只创建一次） ============

_admin_token = None
_user_token = None
_user_name = None


def get_admin_token():
    global _admin_token
    if _admin_token is None:
        r = httpx.post(f"{API_BASE}/auth/login", json=ADMIN_USER, timeout=10)
        assert r.status_code == 200, f"登录失败: {r.text}"
        _admin_token = r.json()["access_token"]
    return _admin_token


def get_headers(token: str):
    return {"Authorization": f"Bearer {token}"}


def get_test_user():
    """获取或创建测试用户（只创建一次）"""
    global _user_token, _user_name
    if _user_token is None:
        admin_token = get_admin_token()
        username = f"fb_test_{uuid.uuid4().hex[:8]}"
        r = httpx.post(
            f"{API_BASE}/invite/admin/generate",
            headers=get_headers(admin_token),
            json={"description": "test"},
            timeout=10,
        )
        assert r.status_code == 200
        invite_code = r.json()["code"]

        r = httpx.post(f"{API_BASE}/auth/register", json={
            "username": username,
            "password": "test123",
            "email": f"{username}@test.com",
            "invite_code": invite_code,
        }, timeout=10)
        assert r.status_code in (200, 201), f"注册失败: {r.status_code} {r.text}"
        _user_token = r.json()["access_token"]
        _user_name = username
    return _user_token, _user_name


# ============ 测试：用户提交反馈 ============

class TestFeedbackSubmit:
    """用户提交反馈测试"""

    def test_submit_bug_feedback(self):
        """正常提交 bug 类型反馈"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "游戏运行时出现崩溃问题，具体表现为场景切换时闪退",
        }, timeout=10)
        assert r.status_code == 201
        data = r.json()
        assert data["feedback_type"] == "bug"
        assert data["status"] == "pending"
        assert data["admin_reply"] is None
        assert "id" in data
        print("  ✓ 提交 bug 反馈成功")

    def test_submit_ui_feedback(self):
        """提交界面问题反馈"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "ui",
            "content": "深色模式下部分文字看不清楚，对比度不够",
        }, timeout=10)
        assert r.status_code == 201
        assert r.json()["feedback_type"] == "ui"
        print("  ✓ 提交界面问题反馈成功")

    def test_submit_suggestion_feedback(self):
        """提交功能建议"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "suggestion",
            "content": "建议增加代码片段收藏夹功能，方便快速复用常用代码",
        }, timeout=10)
        assert r.status_code == 201
        assert r.json()["feedback_type"] == "suggestion"
        print("  ✓ 提交功能建议成功")

    def test_submit_other_feedback(self):
        """提交其他类型反馈"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "other",
            "content": "希望能在文档中增加更多示例",
        }, timeout=10)
        assert r.status_code == 201
        assert r.json()["feedback_type"] == "other"
        print("  ✓ 提交其他反馈成功")

    def test_submit_default_type(self):
        """不指定类型时使用默认值 other"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "content": "默认类型的反馈内容测试",
        }, timeout=10)
        assert r.status_code == 201
        assert r.json()["feedback_type"] == "other"
        print("  ✓ 默认类型为 other")

    def test_submit_without_auth(self):
        """未登录提交反馈应返回 403"""
        r = httpx.post(f"{API_BASE}/feedback", json={
            "feedback_type": "bug",
            "content": "未登录的反馈内容",
        }, timeout=10)
        assert r.status_code == 403
        print("  ✓ 未登录提交被拒绝")


# ============ 测试：边界情况 ============

class TestFeedbackValidation:
    """反馈内容验证测试"""

    def test_content_too_short(self):
        """内容少于5个字符应失败"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "短",
        }, timeout=10)
        assert r.status_code == 422
        print("  ✓ 短内容被拒绝")

    def test_content_at_min_length(self):
        """恰好5个字符应成功"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "ABCDE",
        }, timeout=10)
        assert r.status_code == 201
        print("  ✓ 恰好5字符内容通过")

    def test_content_max_length(self):
        """2000字符内容应成功"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "A" * 2000,
        }, timeout=10)
        assert r.status_code == 201
        assert len(r.json()["content"]) == 2000
        print("  ✓ 2000字符内容通过")

    def test_content_exceeds_max_length(self):
        """超过2000字符应失败"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "A" * 2001,
        }, timeout=10)
        assert r.status_code == 422
        print("  ✓ 超长内容被拒绝")

    def test_invalid_feedback_type(self):
        """无效的反馈类型应被拒绝"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "invalid_type",
            "content": "使用无效类型提交反馈",
        }, timeout=10)
        assert r.status_code == 400
        print("  ✓ 无效类型被拒绝")

    def test_empty_body(self):
        """空请求体应失败"""
        user_token, _ = get_test_user()
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token),
                       json={}, timeout=10)
        assert r.status_code == 422
        print("  ✓ 空请求体被拒绝")


# ============ 测试：用户查看自己的反馈 ============

class TestFeedbackList:
    """用户反馈列表测试"""

    def test_list_own_feedbacks(self):
        """用户查看自己的反馈列表"""
        user_token, _ = get_test_user()
        r = httpx.get(f"{API_BASE}/feedback", headers=get_headers(user_token), timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert "items" in data
        assert "total" in data
        assert data["total"] >= 1  # 前面测试已提交过
        print(f"  ✓ 用户反馈列表正常，共 {data['total']} 条")

    def test_list_pagination(self):
        """分页功能测试"""
        user_token, _ = get_test_user()
        r = httpx.get(f"{API_BASE}/feedback?page=1&page_size=2",
                       headers=get_headers(user_token), timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert len(data["items"]) <= 2
        assert data["page"] == 1
        assert data["page_size"] == 2
        print("  ✓ 分页功能正常")


# ============ 测试：管理员查看反馈列表 ============

class TestAdminFeedbackList:
    """管理员反馈管理测试"""

    def test_admin_list_all_feedbacks(self):
        """管理员查看所有反馈"""
        admin_token = get_admin_token()
        r = httpx.get(f"{API_BASE}/admin/feedbacks",
                       headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert "items" in data
        assert "total" in data
        print(f"  ✓ 管理员列表正常，共 {data['total']} 条")

    def test_admin_filter_by_status(self):
        """按状态筛选反馈"""
        admin_token = get_admin_token()
        r = httpx.get(f"{API_BASE}/admin/feedbacks?status=pending",
                       headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 200
        for item in r.json()["items"]:
            assert item["status"] == "pending"
        print("  ✓ 按状态筛选正常")

    def test_admin_filter_by_type(self):
        """按类型筛选反馈"""
        admin_token = get_admin_token()
        r = httpx.get(f"{API_BASE}/admin/feedbacks?type=bug",
                       headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 200
        for item in r.json()["items"]:
            assert item["feedback_type"] == "bug"
        print("  ✓ 按类型筛选正常")

    def test_non_admin_cannot_list(self):
        """非管理员不能查看所有反馈"""
        user_token, _ = get_test_user()
        r = httpx.get(f"{API_BASE}/admin/feedbacks",
                       headers=get_headers(user_token), timeout=10)
        assert r.status_code == 403
        print("  ✓ 非管理员被拒绝")


# ============ 测试：管理员查看详情 ============

class TestAdminFeedbackDetail:
    """管理员查看反馈详情测试"""

    def test_get_feedback_detail(self):
        """获取反馈详情"""
        admin_token = get_admin_token()
        user_token, username = get_test_user()

        # 提交反馈
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "详情查看测试反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        # 管理员查看详情
        r = httpx.get(f"{API_BASE}/admin/feedbacks/{fb_id}",
                       headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == fb_id
        assert data["username"] == username
        assert data["content"] == "详情查看测试反馈内容"
        print("  ✓ 查看反馈详情正常")

    def test_get_nonexistent_feedback(self):
        """查看不存在的反馈应返回 404"""
        admin_token = get_admin_token()
        r = httpx.get(f"{API_BASE}/admin/feedbacks/nonexistent-id",
                       headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 404
        print("  ✓ 不存在的反馈返回 404")


# ============ 测试：管理员回复反馈 ============

class TestAdminFeedbackReply:
    """管理员回复反馈测试"""

    def test_reply_to_feedback(self):
        """管理员回复反馈"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "回复测试反馈内容，等待管理员回复",
        }, timeout=10)
        fb_id = r.json()["id"]

        r = httpx.post(f"{API_BASE}/admin/feedbacks/{fb_id}/reply",
                       headers=get_headers(admin_token),
                       json={"reply": "感谢您的反馈，我们会尽快修复此问题"},
                       timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "replied"
        assert data["admin_reply"] == "感谢您的反馈，我们会尽快修复此问题"
        assert data["replied_by_name"] == "admin"
        assert data["replied_at"] is not None
        print("  ✓ 管理员回复成功")

    def test_reply_to_nonexistent(self):
        """回复不存在的反馈应返回 404"""
        admin_token = get_admin_token()
        r = httpx.post(f"{API_BASE}/admin/feedbacks/nonexistent-id/reply",
                       headers=get_headers(admin_token),
                       json={"reply": "test reply"},
                       timeout=10)
        assert r.status_code == 404
        print("  ✓ 回复不存在的反馈返回 404")

    def test_reply_updates_status(self):
        """回复后状态变为 replied"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "suggestion",
            "content": "状态变更测试反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]
        assert r.json()["status"] == "pending"

        r = httpx.post(f"{API_BASE}/admin/feedbacks/{fb_id}/reply",
                       headers=get_headers(admin_token),
                       json={"reply": "已收到建议"},
                       timeout=10)
        assert r.json()["status"] == "replied"
        print("  ✓ 回复后状态正确变更为 replied")

    def test_reply_shows_in_user_list(self):
        """用户列表中能看到管理员的回复"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "other",
            "content": "用户列表回复显示测试内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        httpx.post(f"{API_BASE}/admin/feedbacks/{fb_id}/reply",
                    headers=get_headers(admin_token),
                    json={"reply": "管理员已处理"},
                    timeout=10)

        r = httpx.get(f"{API_BASE}/feedback", headers=get_headers(user_token), timeout=10)
        assert r.status_code == 200
        items = r.json()["items"]
        replied = [i for i in items if i["id"] == fb_id]
        assert len(replied) == 1
        assert replied[0]["admin_reply"] == "管理员已处理"
        assert replied[0]["status"] == "replied"
        print("  ✓ 用户列表中能看到回复")

    def test_reply_with_empty_content(self):
        """空回复内容应被拒绝"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "空回复测试反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        r = httpx.post(f"{API_BASE}/admin/feedbacks/{fb_id}/reply",
                       headers=get_headers(admin_token),
                       json={"reply": ""},
                       timeout=10)
        assert r.status_code == 422
        print("  ✓ 空回复被拒绝")


# ============ 测试：管理员删除反馈 ============

class TestAdminFeedbackDelete:
    """管理员删除反馈测试"""

    def test_delete_feedback(self):
        """管理员删除反馈"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "删除测试反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        r = httpx.delete(f"{API_BASE}/admin/feedbacks/{fb_id}",
                         headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 200
        assert r.json()["message"] == "删除成功"
        print("  ✓ 删除反馈成功")

    def test_delete_removes_from_list(self):
        """删除后从列表中消失"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "ui",
            "content": "删除后验证反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        # 删除
        httpx.delete(f"{API_BASE}/admin/feedbacks/{fb_id}",
                     headers=get_headers(admin_token), timeout=10)

        # 列表中不应存在
        r = httpx.get(f"{API_BASE}/admin/feedbacks?page_size=100",
                       headers=get_headers(admin_token), timeout=10)
        ids = [i["id"] for i in r.json()["items"]]
        assert fb_id not in ids
        print("  ✓ 删除后从列表消失")

    def test_delete_nonexistent(self):
        """删除不存在的反馈应返回 404"""
        admin_token = get_admin_token()
        r = httpx.delete(f"{API_BASE}/admin/feedbacks/nonexistent-id",
                         headers=get_headers(admin_token), timeout=10)
        assert r.status_code == 404
        print("  ✓ 删除不存在的反馈返回 404")

    def test_non_admin_cannot_delete(self):
        """非管理员不能删除反馈"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "other",
            "content": "非管理员删除测试内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        r = httpx.delete(f"{API_BASE}/admin/feedbacks/{fb_id}",
                         headers=get_headers(user_token), timeout=10)
        assert r.status_code == 403
        print("  ✓ 非管理员被拒绝删除")

    def test_delete_decreases_count(self):
        """删除后总数减一"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        # 获取删除前总数
        before = httpx.get(f"{API_BASE}/admin/feedbacks?page_size=1",
                           headers=get_headers(admin_token), timeout=10).json()["total"]

        # 提交并删除
        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "计数验证删除测试内容",
        }, timeout=10)
        fb_id = r.json()["id"]
        httpx.delete(f"{API_BASE}/admin/feedbacks/{fb_id}",
                     headers=get_headers(admin_token), timeout=10)

        # 获取删除后总数
        after = httpx.get(f"{API_BASE}/admin/feedbacks?page_size=1",
                          headers=get_headers(admin_token), timeout=10).json()["total"]
        assert after == before
        print("  ✓ 删除后总数正确")


# ============ 测试：邮件服务 ============

class TestEmailService:
    """邮件发送功能测试"""

    def test_email_service_skips_when_not_configured(self):
        """SMTP 未配置时邮件应跳过发送（不报错）"""
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from app.services.email_service import send_email
        import asyncio

        result = asyncio.get_event_loop().run_until_complete(
            send_email("test@test.com", "Test", "<p>Test</p>")
        )
        assert result is False
        print("  ✓ SMTP 未配置时跳过发送")

    def test_reply_sends_email(self):
        """管理员回复时应尝试发送邮件（SMTP 未配置则跳过）"""
        admin_token = get_admin_token()
        user_token, _ = get_test_user()

        r = httpx.post(f"{API_BASE}/feedback", headers=get_headers(user_token), json={
            "feedback_type": "bug",
            "content": "邮件发送测试反馈内容",
        }, timeout=10)
        fb_id = r.json()["id"]

        r = httpx.post(f"{API_BASE}/admin/feedbacks/{fb_id}/reply",
                       headers=get_headers(admin_token),
                       json={"reply": "邮件发送测试回复"},
                       timeout=10)
        assert r.status_code == 200
        assert r.json()["status"] == "replied"
        print("  ✓ 回复成功（邮件跳过不影响流程）")


# ============ 运行测试 ============

def run_all_tests():
    """运行所有测试"""
    test_classes = [
        TestFeedbackSubmit,
        TestFeedbackValidation,
        TestFeedbackList,
        TestAdminFeedbackList,
        TestAdminFeedbackDetail,
        TestAdminFeedbackReply,
        TestAdminFeedbackDelete,
        TestEmailService,
    ]

    total = 0
    passed = 0
    failed = 0
    errors = []

    for cls in test_classes:
        print(f"\n{'='*50}")
        print(f"  {cls.__name__}: {cls.__doc__ or ''}")
        print(f"{'='*50}")

        instance = cls()
        methods = [m for m in dir(instance) if m.startswith("test_")]
        for method_name in sorted(methods):
            total += 1
            method = getattr(instance, method_name)
            try:
                method()
                passed += 1
            except Exception as e:
                failed += 1
                errors.append((f"{cls.__name__}.{method_name}", str(e)))
                print(f"  ✗ {method_name}: {e}")

    print(f"\n{'='*50}")
    print(f"  测试结果: {passed}/{total} 通过, {failed} 失败")
    print(f"{'='*50}")

    if errors:
        print("\n失败详情:")
        for name, err in errors:
            print(f"  - {name}: {err}")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
