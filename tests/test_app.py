import io

import pytest
from reportlab.pdfgen import canvas

import app as web
from matcher import compare, find_skills


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    return web.create_app().test_client()


def pdf(text):
    out = io.BytesIO()
    page = canvas.Canvas(out)
    if text:
        page.drawString(72, 700, text)
    page.save()
    return io.BytesIO(out.getvalue())


def test_similar_names_are_not_confused():
    assert find_skills("JavaScript") == ["JavaScript"]
    assert find_skills("NoSQL and MySQL") == ["MySQL"]
    assert find_skills("C++, C#.") == ["C++", "C#"]


def test_other_spellings_and_line_breaks_match():
    assert set(find_skills("ReactJS, k8s, Spring\nBoot")) == {"React", "Kubernetes", "Spring Boot"}


def test_score():
    assert compare("Java, Docker", "Java, Docker, Kafka, AWS") == {
        "score": 50, "matched": ["Java", "Docker"], "missing": ["Kafka", "AWS"]}
    assert compare("Java", "friendly person")["score"] is None


def test_home_page_opens(client):
    page = client.get("/")
    assert page.status_code == 200 and b"Resume Analyzer" in page.data


def test_pasted_text(client):
    r = client.post("/analyze", data={"resume_text": "Flask", "job_description": "Flask and Redis"})
    assert r.status_code == 200 and r.json["score"] == 50 and r.json["missing"] == ["Redis"]


def test_pdf_upload(client):
    r = client.post("/analyze", data={"resume_file": (pdf("Python and Flask"), "cv.pdf"),
                                      "job_description": "Python, Flask"})
    assert r.json["score"] == 100


@pytest.mark.parametrize("data", [
    {}, {"resume_text": "Java"}, {"resume_text": "x" * 20_001, "job_description": "Java"}])
def test_bad_text_is_rejected(client, data):
    assert client.post("/analyze", data=data).status_code == 400


@pytest.mark.parametrize("make", [lambda: io.BytesIO(b"not a pdf"), lambda: pdf("")])
def test_bad_pdf_is_rejected(client, make):
    r = client.post("/analyze", data={"resume_file": (make(), "cv.pdf"), "job_description": "Java"})
    assert r.status_code == 400 and "PDF" in r.json["error"]


def test_large_file_is_rejected(client):
    r = client.post("/analyze", data={"resume_file": (io.BytesIO(b"x" * 3_000_000), "cv.pdf"),
                                      "job_description": "Java"})
    assert r.status_code == 413


def test_ai_feedback_and_its_failure(client, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    data = {"resume_text": "Java", "job_description": "Java", "ai": "1"}
    monkeypatch.setattr(web, "ai_feedback", lambda *_: "Good match")
    assert client.post("/analyze", data=data).json["feedback"] == "Good match"

    def fail(*_):
        raise RuntimeError("secret detail")
    monkeypatch.setattr(web, "ai_feedback", fail)
    r = client.post("/analyze", data=data)
    assert r.status_code == 200 and r.json["score"] == 100 and b"secret" not in r.data
