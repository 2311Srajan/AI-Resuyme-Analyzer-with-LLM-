# AI Resume Analyzer

**Author:** Srajan Mishra ([GitHub](https://github.com/2311Srajan) · [LinkedIn](https://linkedin.com/in/srajanmishra23))

**Live demo:** https://resume-analyzer-4jlf.onrender.com (free hosting: the first visit can take about a minute)

A Flask app that compares a resume with a job description. It shows a skill match score, the skills found and the skills missing.

## What it does

- Takes a resume as a PDF or as pasted text.
- Finds about 55 common tech skills, including other spellings such as "ReactJS" or "k8s". This part runs locally and needs no API key.
- Can add written feedback from an OpenAI model. This is optional and off by default. If the AI call fails, the skill match still works.

The score is the share of known skills in the job description that the resume also names. It is not the score of any company's hiring system.

## Run

```bash
pip install -r requirements.txt
python app.py        # http://127.0.0.1:5000
```

For AI feedback, copy `.env.example` to `.env` and add your OpenAI key.

## Test

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover similar names (Java and JavaScript), PDF upload, unreadable and oversized files, and a failing AI service. The AI call itself is replaced by a stand-in in the tests.

Built with AI coding tools.
