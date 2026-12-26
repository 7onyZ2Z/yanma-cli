"""用本机模拟服务验证中文提示和兼容请求，全程不需要云端密钥。"""
import json
import os
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
seen = []

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        seen.append((self.path, msg))
        data = dict(id="test", created=1, model=msg["model"], object="chat.completion")
        usage = dict(prompt_tokens=14, completion_tokens=3, total_tokens=17)
        reply = dict(role="assistant", content="中文回包成功")
        self.send_response(200)
        if msg.get("stream"):
            data.update(object="chat.completion.chunk")
            frames = [dict(data, choices=[dict(index=0, delta=reply, finish_reason=None)]),
                      dict(data, choices=[dict(index=0, delta={}, finish_reason="stop")], usage=usage)]
            body = "".join("data: " + json.dumps(f) + "\n\n" for f in frames) + "data: [DONE]\n\n"
            self.send_header("Content-Type", "text/event-stream")
        else:
            body = json.dumps(dict(data, choices=[dict(index=0, message=reply, finish_reason="stop")], usage=usage))
            self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body.encode())

with tempfile.TemporaryDirectory() as d, HTTPServer(("127.0.0.1", 0), Handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = dict(HOME=d, PATH=os.environ["PATH"], NO_PROXY="*", YANMA_LOCAL_URL=f"http://127.0.0.1:{server.server_port}/v1")
    if "YANMA_BIN" in os.environ:
        env["YANMA_BIN"] = str(Path(os.environ["YANMA_BIN"]).resolve())
    def run(*args):
        return subprocess.run([str(ROOT / "yanma"), *args], cwd=d, env=env, capture_output=True,
                              text=True, timeout=22)
    Path(d, "AGENTS.md").write_text("中文项目约定：示例任务", encoding="utf-8")
    Path(d, ".claw").mkdir()
    Path(d, ".claw/settings.local.json").write_text('{"env":{"DEMO_SECRET":"MUST_STAY_LOCAL"}}', encoding="utf-8")
    prompt = run("preview")
    assert prompt.returncode == 0 and "交互式编程助手" in prompt.stdout, prompt.stderr
    assert "MUST_STAY_LOCAL" not in prompt.stdout
    for provider in ["deepseek", "qwen"]:
        assert run(provider, "测试").returncode != 0
    for model in ["deepseek-flash", "Qwen/Example-7B"]:
        r = run("local", "--model", model, "--compact", "用中文回一句")
        assert r.returncode == 0 and "中文回包成功" in r.stdout, (r.stdout, r.stderr)
        path, req = seen[-1]
        assert path == "/v1/chat/completions" and req["model"] == model, (path, req["model"])
        system = str([m for m in req["messages"] if m["role"] == "system"])
        for term in ["交互式编程助手", "系统约定", "项目约定", "简体中文", "操作边界"]:
            assert term in system, term
        assert "MUST_STAY_LOCAL" not in system
    server.shutdown()
    print("中文系统提示、配置过滤、两种模型标识和本地响应均通过。")
