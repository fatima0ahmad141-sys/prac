import groq
import httpx

import ai
from conftest import login

# Tests never call the real AI: monkeypatch swaps in a fake


def test_ai_summary(client, monkeypatch):
    fake = ai.Summary(summary="A busy week", next_task="Write tests", tips=[])
    monkeypatch.setattr(ai, "summarize", lambda tasks: fake)
    headers = login(client)
    client.post("/tasks", json={"title": "Write tests"}, headers=headers)
    r = client.post("/ai/summary", headers=headers)
    assert r.status_code == 200
    assert r.json()["next_task"] == "Write tests"


def test_ai_gets_only_my_tasks(client, monkeypatch):
    seen = []

    def fake(tasks):
        seen.extend(tasks)
        return ai.Summary(summary="ok", next_task="Mine", tips=[])

    monkeypatch.setattr(ai, "summarize", fake)
    alice = login(client, "alice@mail.com")
    bob = login(client, "bob@mail.com")
    client.post("/tasks", json={"title": "Mine"}, headers=alice)
    client.post("/tasks", json={"title": "Not mine"}, headers=bob)
    client.post("/ai/summary", headers=alice)
    assert seen == [{"title": "Mine", "status": "todo", "priority": "medium"}]


def test_ai_summary_needs_tasks(client):
    assert client.post("/ai/summary", headers=login(client)).status_code == 400


def test_ai_summary_needs_login(client):
    assert client.post("/ai/summary").status_code == 401


def test_bad_ai_answer_is_502(client, monkeypatch):
    def broken(tasks):
        raise ValueError("not our JSON")

    monkeypatch.setattr(ai, "summarize", broken)
    headers = login(client)
    client.post("/tasks", json={"title": "Write tests"}, headers=headers)
    r = client.post("/ai/summary", headers=headers)
    assert r.status_code == 502


def test_ai_rate_limit_is_429(client, monkeypatch):
    def busy(tasks):
        request = httpx.Request("POST", "https://api.groq.com")
        response = httpx.Response(429, request=request)
        raise groq.RateLimitError("rate limit", response=response, body=None)

    monkeypatch.setattr(ai, "summarize", busy)
    headers = login(client)
    client.post("/tasks", json={"title": "Write tests"}, headers=headers)
    assert client.post("/ai/summary", headers=headers).status_code == 429
