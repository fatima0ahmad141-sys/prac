from conftest import login

USER = {"email": "sara@mail.com", "name": "Sara", "password": "secret123"}


def test_register(client):
    r = client.post("/auth/register", json=USER)
    assert r.status_code == 201
    assert r.json()["name"] == "Sara"
    assert "password" not in r.json()
    assert "password_hash" not in r.json()


def test_same_email_twice_is_rejected(client):
    client.post("/auth/register", json=USER)
    r = client.post("/auth/register", json=USER)
    assert r.status_code == 409
    assert r.json()["detail"] == "Email already used"


def test_short_password_is_rejected(client):
    r = client.post("/auth/register", json={**USER, "password": "123"})
    assert r.status_code == 422


def test_wrong_password_cannot_log_in(client):
    client.post("/auth/register", json=USER)
    form = {"username": USER["email"], "password": "wrong-pass"}
    assert client.post("/auth/login", data=form).status_code == 401


def test_me_says_hello(client):
    r = client.get("/auth/me", headers=login(client, "sara@mail.com"))
    assert r.status_code == 200
    assert r.json()["email"] == "sara@mail.com"


def test_bad_token_is_rejected(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer not-a-token"})
    assert r.status_code == 401
