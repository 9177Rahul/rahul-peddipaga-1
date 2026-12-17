"""Tests for private background image isolation, validation, and Java compiler proxy."""
from io import BytesIO
from PIL import Image
from tests.conftest import create_active_student


def _make_png_bytes(color=(37, 99, 235)) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", (32, 32), color=color)
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_background_ownership_isolation_and_validation(app, client):
    stu_a = create_active_student(app, "24CS101", "a@test.edu")
    stu_b = create_active_student(app, "24CS102", "b@test.edu")

    # Log in as Student A
    client.post("/auth/student/login", data={"registration_number": "24CS101", "password": "Student!123"})

    # Reject non-image upload
    bad_up = client.post(
        "/student/background",
        data={"background": (BytesIO(b"not an image script"), "evil.png")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Invalid or corrupted image file" in bad_up.data

    # Valid PNG upload
    good_up = client.post(
        "/student/background",
        data={"background": (BytesIO(_make_png_bytes()), "bg.png")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert good_up.status_code == 200
    assert b"Personal dashboard background saved" in good_up.data
    assert f"/storage/background/{stu_a.id}".encode() in good_up.data

    # Student A can fetch own background
    assert client.get(f"/storage/background/{stu_a.id}").status_code == 200
    client.post("/auth/logout")

    # Student B does NOT get Student A's background on dashboard and gets 403 on direct fetch
    client.post("/auth/student/login", data={"registration_number": "24CS102", "password": "Student!123"})
    dash_b = client.get("/student/dashboard")
    assert dash_b.status_code == 200
    assert f"/storage/background/{stu_a.id}".encode() not in dash_b.data
    assert client.get(f"/storage/background/{stu_a.id}").status_code == 403
    assert client.get(f"/storage/background/{stu_b.id}").status_code == 404


def test_compiler_proxy_handles_success_and_does_not_leak_secrets(app, client, monkeypatch):
    create_active_student(app, "24CS101", "a@test.edu")
    client.post("/auth/student/login", data={"registration_number": "24CS101", "password": "Student!123"})

    app.config["COMPILER_PROVIDER"] = "piston_compatible"
    app.config["COMPILER_API_URL"] = "https://api.onlinecompiler.io/api/v2/execute"
    app.config["COMPILER_API_KEY"] = "SECRET_SHOULD_NOT_LEAK"

    class FakeResp:
        status_code = 200

        def json(self):
            return {
                "compile": {"code": 0, "stderr": ""},
                "run": {"code": 0, "stdout": "Hello OOPsVerse!\n", "stderr": ""},
            }

    import app.services.compiler_service as cs

    monkeypatch.setattr(cs.requests, "post", lambda *args, **kwargs: FakeResp())

    res = client.post(
        "/compiler/run",
        json={"code": "public class Main { public static void main(String[] a){ System.out.println(\"Hello OOPsVerse!\"); } }"},
    )
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["ok"] is True
    assert "Hello OOPsVerse!" in payload["stdout"]
    assert "SECRET_SHOULD_NOT_LEAK" not in str(payload)
