from fastapi.testclient import TestClient

from backend.main import app


def test_vercel_preview_origin_passes_login_preflight():
    client = TestClient(app)

    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": (
                "https://muti-agent-ai-research-system-25p344d7j.vercel.app"
            ),
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "https://muti-agent-ai-research-system-25p344d7j.vercel.app"
    )
    assert "POST" in response.headers["access-control-allow-methods"]


def test_unrelated_vercel_origin_is_not_allowed():
    client = TestClient(app)

    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://unrelated-project.vercel.app",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
