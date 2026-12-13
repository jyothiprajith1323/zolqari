"""Verify real Codex protocol behavior with a loopback-only scripted provider."""

import json
import shutil
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fixtures import environment
from live_codex import client, skills
from live_native import SKILL_NAME, install, package

PARENT = "gpt-5.4"
CHILD = "gpt-5.5"
CALL = "advisor-fixture-spawn"
MESSAGE = "Advisor child fixture request"


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        if self.path != "/v1/responses":
            self.send_error(404)
            return
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        body = json.dumps(request["input"])
        spawn = "explicitly delegate the fixture check" in body and CALL not in body
        marker = "spawn" if spawn else "child" if request["model"] == CHILD else "parent"
        item = {"type": "message", "role": "assistant", "id": f"msg-{marker}",
                "content": [{"type": "output_text", "text": f"Fixture {marker} complete"}]}
        if spawn:
            item = {"type": "function_call", "call_id": CALL, "namespace": "multi_agent_v1",
                    "name": "spawn_agent", "arguments": json.dumps({
                        "message": MESSAGE, "agent_type": "advisor_diagnosis",
                    })}
        response = {"id": f"resp-{marker}", "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}}
        events = (
            {"type": "response.created", "response": response},
            {"type": "response.output_item.done", "item": item},
            {"type": "response.completed", "response": response},
        )
        payload = "".join(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events).encode()
        self.server.requests.append((marker, request))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def verify(binary, root, provider):
    env, cwd, _, home, _ = environment(root, real=True)
    (home / "config.toml").write_text(f'''\
model = "{PARENT}"
model_reasoning_effort = "low"
model_provider = "advisor_fixture"
approval_policy = "on-request"
sandbox_mode = "read-only"
web_search = "disabled"

[analytics]
enabled = false

[model_providers.advisor_fixture]
name = "Advisor loopback fixture"
base_url = "http://127.0.0.1:{provider.server_port}/v1"
wire_api = "responses"
''')
    installed = install(binary, env, cwd, package(root / "market"))
    skill = Path(installed["installedPath"]) / "skills/advisor"
    agents = home / "agents"
    agents.mkdir()
    for role in (skill / "references/agents").glob("*.toml"):
        data = role.read_text()
        if role.stem == "advisor_diagnosis":
            data += f'\nmodel = "{CHILD}"\nmodel_reasoning_effort = "high"\n'
        (agents / role.name).write_text(data)

    check_turn(binary, env, cwd, provider, skill)
    check_shared(binary, env, cwd, provider, root)


def check_turn(binary, env, cwd, provider, skill):
    with client([binary, "app-server", "--listen", "stdio://"], env, cwd) as (request, event):
        assert any(s["name"] == SKILL_NAME and s["enabled"] for s in skills(request, cwd))
        thread = request(3, "thread/start", {"cwd": str(cwd), "ephemeral": True})
        thread_id = thread["thread"]["id"]
        assert thread["model"] == PARENT
        turn = request(4, "turn/start", {"threadId": thread_id, "input": [
            {"type": "text", "text": "Advisor status and explicitly delegate the fixture check."},
            {"type": "skill", "name": SKILL_NAME, "path": str(skill / "SKILL.md")},
        ]})
        spawn = None
        for _ in range(100):
            message = event()
            params = message.get("params", {})
            if message.get("method") == "item/completed" and params.get("item", {}).get("id") == CALL:
                spawn = params["item"]
            if (message.get("method") == "turn/completed" and params["threadId"] == thread_id
                    and params["turn"]["id"] == turn["turn"]["id"]):
                assert params["turn"]["status"] == "completed"
                break
        else:
            raise AssertionError("Parent fixture turn did not finish")
        assert spawn is not None and spawn["type"] == "collabAgentToolCall", spawn
        assert spawn["status"] == "completed" and spawn["receiverThreadIds"]
        assert (spawn["model"], spawn["reasoningEffort"]) == (CHILD, "high"), spawn
        for _ in range(100):
            if any(marker == "child" for marker, _ in provider.requests):
                break
            time.sleep(0.05)
        recorded = dict(provider.requests)
        assert recorded["parent"]["model"] == PARENT
        assert recorded["child"]["model"] == CHILD and recorded["child"]["reasoning"]["effort"] == "high"
        parent_prompt = json.dumps(recorded["spawn"]["input"])
        assert "Change persisted controls only at the user's request" in parent_prompt
        assert "advisor_security" in json.dumps(recorded["spawn"]["tools"])
        child_prompt = json.dumps(recorded["child"])
        assert MESSAGE in child_prompt and "identify the deciding invariant" in child_prompt
        print("Real Codex skill injection passed against the fixture provider.", flush=True)
        print(f"Fixture execution metadata: parent {PARENT}, advisor_diagnosis {CHILD}/high.", flush=True)


def check_shared(binary, env, cwd, provider, root):
    socket = root / "advisor.sock"
    endpoint = f"unix://{socket}"
    with subprocess.Popen([binary, "app-server", "--listen", endpoint], env=env, cwd=cwd,
                          stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL) as server:
        try:
            for _ in range(100):
                if socket.exists():
                    break
                assert server.poll() is None, "Shared app server exited at startup"
                time.sleep(0.05)
            else:
                raise AssertionError("Shared app server did not create its socket")
            for message in ("First shared socket fixture", "Second shared socket fixture"):
                result = subprocess.run([binary, "exec", "--remote", endpoint, "--ephemeral",
                                         "--skip-git-repo-check", "--json", message], env=env, cwd=cwd,
                                        capture_output=True, text=True, timeout=30)
                assert result.returncode == 0, result.stderr + result.stdout
                assert any(json.loads(line).get("type") == "turn.completed" for line in result.stdout.splitlines())
                assert any(message in (body := json.dumps(request["input"])) and SKILL_NAME in body
                           for _, request in provider.requests)
            print("Two real Codex clients discovered Advisor through one shared app-server socket.", flush=True)
        finally:
            server.terminate()
            server.wait(timeout=10)


if __name__ == "__main__":
    binary = shutil.which("codex")
    if binary is None:
        raise SystemExit("This fixture requires a real Codex installation.")
    with ThreadingHTTPServer(("127.0.0.1", 0), Provider) as provider:
        provider.requests = []
        worker = threading.Thread(target=provider.serve_forever, daemon=True)
        worker.start()
        try:
            with tempfile.TemporaryDirectory(prefix="advisor-protocol-") as temp:
                verify(binary, Path(temp).resolve(), provider)
        finally:
            provider.shutdown()
            worker.join()
