from app import app

def test_home():
    r = app.test_client().get("/")
    assert r.status_code == 200

def test_health():
    r = app.test_client().get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"

def test_version():
    r = app.test_client().get("/version")
    assert r.status_code == 200
    assert "version" in r.get_json()

def test_metrics():
    client = app.test_client()
    client.get("/health")
    r = client.get("/metrics")
    assert r.status_code == 200
    assert b"http_requests_total" in r.data
