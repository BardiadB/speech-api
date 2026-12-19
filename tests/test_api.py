# test_api.py: تست سرویس با مترجم جعلی (بدون GPU)
import pytest
from fastapi.testclient import TestClient

from app.api import app, get_transcriber
from app.transcribers import FakeTranscriber
from tests.helpers import make_wav


@pytest.fixture  # تابع آماده‌ساز: قبل از هر تستی که اسم client را بگیرد اجرا می‌شود
def client():
    # هر جا get_transcriber خواسته شد، Fake بده (جایگزینی وابستگی)
    app.dependency_overrides[get_transcriber] = lambda: FakeTranscriber("hello world")
    # بدون «with»، lifespan اجرا نمی‌شود و مدل واقعی ساخته نمی‌شود
    yield TestClient(app)
    app.dependency_overrides.clear()  # بعد از تست پاک می‌کنیم تا تست‌ها روی هم اثر نگذارند


def upload(client, data=None, name="a.wav", **params):
    # تابع کمکی: فایل را به شکل multipart می‌فرستد؛ params = پارامترهای آدرس
    data = make_wav(1.0) if data is None else data
    return client.post("/transcribe", files={"file": (name, data, "audio/wav")}, params=params)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "model": "fake", "device": "cpu"}


def test_transcribe_ok(client):
    # آپلود موفق: کد ۲۰۰ و متن مترجم جعلی
    r = upload(client)
    assert r.status_code == 200
    body = r.json()
    assert body["text"] == "hello world"
    assert body["duration"] == 1.0


def test_language_option_is_passed(client):
    # گزینه‌ی زبان به مترجم می‌رسد
    assert upload(client, language="fa").json()["language"] == "fa"


def test_wrong_extension_is_415(client):
    assert upload(client, name="notes.txt").status_code == 415


def test_empty_file_is_400(client):
    assert upload(client, data=b"").status_code == 400


def test_bad_language_is_422(client):
    # english دو حرفی نیست ⟵ FastAPI خودش ۴۲۲ می‌دهد
    assert upload(client, language="english").status_code == 422


def test_bad_beam_size_is_422(client):
    assert upload(client, beam_size=99).status_code == 422


def test_missing_file_is_422(client):
    # درخواست بدون فایل
    assert client.post("/transcribe").status_code == 422