"""Compares a resume with a job description by skill. No network, no API key."""
import re

# Skill -> other spellings that count as the same skill.
SKILLS = {
    "Java": [], "Python": [], "C++": ["cpp"], "C#": [], "JavaScript": [], "TypeScript": [],
    "Kotlin": [], "Golang": [], "SQL": [], "HTML": ["html5"], "CSS": ["css3"],
    "React": ["react.js", "reactjs"], "Next.js": ["nextjs"], "Angular": [], "Vue": ["vue.js", "vuejs"],
    "Node.js": ["nodejs"], "Express": ["express.js"], "Spring Boot": ["springboot"], "Django": [],
    "Flask": [], "FastAPI": [], "Flutter": [], "REST API": ["rest apis", "restful", "restful apis"],
    "GraphQL": [], "Microservices": ["microservice"], "PostgreSQL": ["postgres"], "MySQL": [],
    "MongoDB": ["mongo"], "Redis": [], "Kafka": [], "Docker": [], "Kubernetes": ["k8s"],
    "AWS": ["amazon web services"], "Azure": [], "GCP": ["google cloud"], "Git": ["github", "gitlab"],
    "CI/CD": ["ci cd", "github actions", "jenkins"], "Linux": [],
    "Data Structures": ["dsa", "data structures and algorithms"],
    "OOP": ["object-oriented programming", "object oriented programming"],
    "Machine Learning": ["ml"], "Deep Learning": [], "NLP": ["natural language processing"],
    "LLM": ["llms", "large language models"], "RAG": ["retrieval-augmented generation"],
    "TensorFlow": [], "PyTorch": [], "scikit-learn": ["sklearn"], "Pandas": [], "NumPy": [],
    "Power BI": [], "Tableau": [], "Excel": [], "Unit Testing": ["unit tests", "junit", "pytest"],
    "Agile": ["scrum"],
}


def _pattern(words):
    # "C" must not match inside "C++", and "Java" must not match inside "JavaScript".
    joined = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    return re.compile(rf"(?<![\w+#])(?:{joined})(?![\w+#])", re.IGNORECASE)


_PATTERNS = {skill: _pattern([skill, *others]) for skill, others in SKILLS.items()}


def find_skills(text):
    text = re.sub(r"\s+", " ", text)  # a PDF can break "Spring Boot" over two lines
    return [skill for skill, pattern in _PATTERNS.items() if pattern.search(text)]


def compare(resume, job):
    wanted = find_skills(job)
    have = set(find_skills(resume))
    matched = [s for s in wanted if s in have]
    return {
        # None, not 0: a job text with no known skill cannot be scored.
        "score": round(100 * len(matched) / len(wanted)) if wanted else None,
        "matched": matched,
        "missing": [s for s in wanted if s not in have],
    }
