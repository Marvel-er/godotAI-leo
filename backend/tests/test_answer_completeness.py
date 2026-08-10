# -*- coding: utf-8 -*-
"""
项目问答模式回答完整性测试
测试不同复杂度问题的回答质量，验证 Token 限制下回答的完整性
"""
import httpx
import json
import time
import pytest

BASE_URL = "http://localhost:8000"


def get_auth_headers(username: str = "user2", password: str = "user2pass123"):
    """获取认证 headers"""
    r = httpx.post(f"{BASE_URL}/api/auth/login", json={"username": username, "password": password})
    if r.status_code != 200:
        pytest.skip(f"登录失败: {r.status_code}")
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def get_first_project(headers: dict):
    """获取第一个项目"""
    r = httpx.get(f"{BASE_URL}/api/projects", headers=headers)
    if r.status_code != 200:
        pytest.skip("获取项目列表失败")
    projects = r.json()
    if isinstance(projects, dict):
        projects = projects.get("projects", [])
    if not projects:
        pytest.skip("没有可用项目")
    return projects[0]


def collect_stream_response(project_id: str, message: str, headers: dict, history=None) -> dict:
    """收集流式响应，返回完整内容和元信息"""
    body = {"message": message, "stream": True}
    if history:
        body["history"] = history

    full_content = ""
    error = None
    chunk_count = 0
    start_time = time.time()

    with httpx.stream("POST", f"{BASE_URL}/api/projects/{project_id}/chat",
                       json=body, headers=headers, timeout=120.0) as r:
        for line in r.iter_lines():
            if line.startswith("data: "):
                try:
                    data = json.loads(line[6:])
                    if data.get("content"):
                        full_content += data["content"]
                        chunk_count += 1
                    if data.get("error"):
                        error = data["error"]
                    if data.get("done"):
                        break
                except json.JSONDecodeError:
                    pass

    elapsed = time.time() - start_time
    return {
        "content": full_content,
        "error": error,
        "chunk_count": chunk_count,
        "length": len(full_content),
        "elapsed": round(elapsed, 2),
    }


class TestAnswerCompleteness:
    """回答完整性测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.headers = get_auth_headers()
        project = get_first_project(self.headers)
        self.project_id = project["project_id"]
        self.project_name = project.get("name", "unknown")

    def test_simple_question_completeness(self):
        """测试简单问题的回答完整性"""
        result = collect_stream_response(
            self.project_id,
            "这个项目是做什么的？简要介绍一下",
            self.headers
        )
        assert result["error"] is None, f"请求出错: {result['error']}"
        assert result["length"] > 50, f"回答过短: {result['length']}字符"
        assert result["chunk_count"] > 0, "没有收到任何内容块"
        # 简单问题回答不应为空
        print(f"\n[简单问题] 长度={result['length']}字符, 耗时={result['elapsed']}s")

    def test_complex_question_completeness(self):
        """测试复杂问题的回答完整性"""
        result = collect_stream_response(
            self.project_id,
            "请详细分析这个项目的架构设计，包括场景结构、脚本组织方式、核心功能模块之间的关系，以及可能的改进建议",
            self.headers
        )
        assert result["error"] is None, f"请求出错: {result['error']}"
        assert result["length"] > 200, f"复杂问题回答过短: {result['length']}字符"
        # 回答应以完整句子结尾
        content = result["content"].rstrip()
        assert content[-1] in '。！？.!?\n```）】}》>', \
            f"回答可能被截断，最后字符: {repr(content[-1])}"
        print(f"\n[复杂问题] 长度={result['length']}字符, 耗时={result['elapsed']}s")

    def test_code_generation_completeness(self):
        """测试代码生成的完整性"""
        result = collect_stream_response(
            self.project_id,
            "给这个游戏添加一个简单的计分系统脚本",
            self.headers
        )
        assert result["error"] is None, f"请求出错: {result['error']}"
        assert result["length"] > 100, f"代码回答过短: {result['length']}字符"
        # 代码块应完整闭合
        content = result["content"]
        code_block_count = content.count("```")
        if code_block_count > 0:
            assert code_block_count % 2 == 0, \
                f"代码块未完整闭合: 有{code_block_count}个```标记"
        print(f"\n[代码生成] 长度={result['length']}字符, 代码块标记={code_block_count}个")

    def test_multi_turn_context_retention(self):
        """测试多轮对话的上下文保持"""
        # 第一轮
        r1 = collect_stream_response(
            self.project_id,
            "这个项目的主要脚本有哪些？",
            self.headers
        )
        assert r1["error"] is None, f"第一轮出错: {r1['error']}"
        assert r1["length"] > 30, "第一轮回答过短"

        # 第二轮 - 引用第一轮内容
        history = [
            {"role": "user", "content": "这个项目的主要脚本有哪些？"},
            {"role": "assistant", "content": r1["content"]}
        ]
        r2 = collect_stream_response(
            self.project_id,
            "请详细介绍第一个脚本的功能",
            self.headers,
            history=history
        )
        assert r2["error"] is None, f"第二轮出错: {r2['error']}"
        assert r2["length"] > 50, "第二轮回答过短"
        print(f"\n[多轮对话] 第一轮={r1['length']}字符, 第二轮={r2['length']}字符")

    def test_no_truncation_markers(self):
        """测试回答中不包含截断标记"""
        result = collect_stream_response(
            self.project_id,
            "解释一下Godot的信号系统是如何工作的",
            self.headers
        )
        assert result["error"] is None, f"请求出错: {result['error']}"
        content = result["content"]
        # 不应包含截断提示
        bad_markers = ["回答可能不完整", "如需更详细请追问", "如需更详细的回答"]
        for marker in bad_markers:
            assert marker not in content, f"发现截断标记: {marker}"
        print(f"\n[无截断标记] 长度={result['length']}字符")

    def test_response_time_reasonable(self):
        """测试响应时间在合理范围内"""
        result = collect_stream_response(
            self.project_id,
            "你好",
            self.headers
        )
        assert result["error"] is None, f"请求出错: {result['error']}"
        assert result["elapsed"] < 60, f"响应时间过长: {result['elapsed']}s"
        print(f"\n[响应时间] {result['elapsed']}s")


class TestModelConfigCompliance:
    """模型配置合规性测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        self.headers = get_auth_headers()

    def test_max_tokens_adequate(self):
        """测试模型配置的 max_tokens 足够大"""
        r = httpx.get(f"{BASE_URL}/api/models", headers=self.headers)
        assert r.status_code == 200
        models = r.json()
        if isinstance(models, dict):
            models = models.get("models", [])
        for m in models:
            if m.get("is_active"):
                assert m.get("max_tokens", 0) >= 4096, \
                    f"模型 {m['model_name']} max_tokens={m.get('max_tokens')} 不足4096"

    def test_model_provider_reachable(self):
        """测试模型提供商可达"""
        r = httpx.get(f"{BASE_URL}/api/models", headers=self.headers)
        assert r.status_code == 200
        models = r.json()
        if isinstance(models, dict):
            models = models.get("models", [])
        active = [m for m in models if m.get("is_active")]
        assert len(active) > 0, "没有激活的模型"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "-s"])
