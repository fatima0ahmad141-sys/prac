from conftest import login


def add(client, headers, title="Write tests", priority="medium"):
    return client.post("/tasks", json={"title": title, "priority": priority}, headers=headers).json()


# ---------- the happy paths ----------


def test_create_task(client):
    task = {"title": "Write tests", "priority": "high"}
    r = client.post("/tasks", json=task, headers=login(client))
    assert r.status_code == 201
    assert r.json()["title"] == "Write tests"
    assert r.json()["status"] == "todo"


def test_list_only_my_tasks(client):
    alice = login(client, "alice@mail.com")
    bob = login(client, "bob@mail.com")
    add(client, alice, "Alice's task")
    add(client, bob, "Bob's task")
    titles = [t["title"] for t in client.get("/tasks", headers=alice).json()]
    assert titles == ["Alice's task"]


def test_patch_status(client):
    headers = login(client)
    task = add(client, headers)
    r = client.patch(f"/tasks/{task['id']}", json={"status": "doing"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "doing"
    assert r.json()["title"] == "Write tests"  # PATCH keeps what wasn't sent


def test_put_replaces_the_task(client):
    headers = login(client)
    task = add(client, headers)
    r = client.put(
        f"/tasks/{task['id']}", json={"title": "New title", "priority": "low"}, headers=headers
    )
    assert r.status_code == 200
    assert r.json()["title"] == "New title"
    assert r.json()["priority"] == "low"


def test_delete_task(client):
    headers = login(client)
    task = add(client, headers)
    assert client.delete(f"/tasks/{task['id']}", headers=headers).status_code == 204
    assert client.get(f"/tasks/{task['id']}", headers=headers).status_code == 404


def test_filter_by_status_and_priority(client):
    headers = login(client)
    add(client, headers, "Low one", "low")
    high = add(client, headers, "High one", "high")
    client.patch(f"/tasks/{high['id']}", json={"status": "done"}, headers=headers)
    r = client.get("/tasks?status=done&priority=high", headers=headers)
    assert [t["title"] for t in r.json()] == ["High one"]


def test_skip_and_limit(client):
    headers = login(client)
    for i in range(1, 6):
        add(client, headers, f"Task {i}")
    r = client.get("/tasks?skip=2&limit=2", headers=headers)
    assert [t["title"] for t in r.json()] == ["Task 3", "Task 4"]


# ---------- what must fail ----------


def test_tasks_need_login(client):
    assert client.get("/tasks").status_code == 401


def test_empty_title_is_rejected(client):
    r = client.post("/tasks", json={"title": ""}, headers=login(client))
    assert r.status_code == 422


def test_unknown_priority_is_rejected(client):
    r = client.post("/tasks", json={"title": "x", "priority": "urgent"}, headers=login(client))
    assert r.status_code == 422


def test_limit_over_100_is_rejected(client):
    assert client.get("/tasks?limit=101", headers=login(client)).status_code == 422


def test_unknown_id_is_404(client):
    assert client.get("/tasks/999", headers=login(client)).status_code == 404


def test_bob_cannot_see_alices_task(client):
    alice = login(client, "alice@mail.com")
    bob = login(client, "bob@mail.com")
    task = client.post("/tasks", json={"title": "Secret"}, headers=alice).json()
    r = client.get(f"/tasks/{task['id']}", headers=bob)
    assert r.status_code == 404


def test_bob_cannot_delete_alices_task(client):
    alice = login(client, "alice@mail.com")
    bob = login(client, "bob@mail.com")
    task = add(client, alice, "Secret")
    assert client.delete(f"/tasks/{task['id']}", headers=bob).status_code == 404
    assert client.get(f"/tasks/{task['id']}", headers=alice).status_code == 200


# ---------- bonus endpoints ----------


def test_search_ignores_case(client):
    headers = login(client)
    add(client, headers, "Write TESTS")
    add(client, headers, "Deploy")
    r = client.get("/tasks?q=test", headers=headers)
    assert [t["title"] for t in r.json()] == ["Write TESTS"]


def test_move_goes_todo_doing_done(client):
    headers = login(client)
    task = add(client, headers)
    url = f"/tasks/{task['id']}/move"
    assert client.post(url, headers=headers).json()["status"] == "doing"
    assert client.post(url, headers=headers).json()["status"] == "done"
    assert client.post(url, headers=headers).status_code == 409  # already done


def test_stats_counts_per_status(client):
    headers = login(client)
    for title in ("A", "B", "C"):
        add(client, headers, title)
    first = client.get("/tasks", headers=headers).json()[0]
    client.post(f"/tasks/{first['id']}/move", headers=headers)
    r = client.get("/stats", headers=headers)
    assert r.json() == {"todo": 2, "doing": 1, "done": 0}


def test_stats_are_per_user(client):
    alice = login(client, "alice@mail.com")
    add(client, alice)
    bob = login(client, "bob@mail.com")
    assert client.get("/stats", headers=bob).json() == {"todo": 0, "doing": 0, "done": 0}
