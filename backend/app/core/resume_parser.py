import re

import pymupdf


SKILLS = [
    # Programming Languages
    "Java", "Python", "C", "C++", "C#",
    "JavaScript", "TypeScript", "Go", "Rust",
    "Kotlin", "Swift", "PHP", "Ruby", "R",

    # Backend Development
    "Spring Boot", "Spring", "Hibernate", "JDBC",
    "FastAPI", "Flask", "Django", "Node.js",
    "Express.js", "REST API", "GraphQL",
    "Microservices", "ASP.NET",

    # Frontend Development
    "HTML", "CSS", "React", "Angular", "Vue.js",
    "Next.js", "Tailwind CSS", "Bootstrap", "Redux",

    # Databases
    "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "SQLite", "Redis", "Oracle", "SQL Server",
    "NoSQL", "Firebase",

    # Artificial Intelligence and Machine Learning
    "Artificial Intelligence", "Machine Learning",
    "Deep Learning", "Natural Language Processing",
    "Computer Vision", "Generative AI",
    "Large Language Models", "Prompt Engineering",
    "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    "OpenCV", "Hugging Face", "LangChain",
    "RAG", "TF-IDF", "Logistic Regression",
    "Naive Bayes", "Neural Networks",

    # Data Science and Analytics
    "Data Science", "Data Analysis", "Data Analytics",
    "Pandas", "NumPy", "Matplotlib", "Seaborn",
    "SciPy", "Jupyter", "Excel", "Power BI",
    "Tableau", "DAX", "Statistics",
    "Data Visualization", "Data Cleaning",
    "Data Engineering", "ETL", "Apache Spark",
    "Apache Kafka", "Hadoop", "Snowflake",

    # Cloud and DevOps
    "AWS", "Azure", "Google Cloud",
    "Docker", "Kubernetes", "Jenkins",
    "Terraform", "CI/CD", "Linux",
    "Git", "GitHub", "GitLab",
    "GitHub Actions", "Bash", "PowerShell",

    # Software Engineering
    "Data Structures", "Algorithms", "OOP",
    "System Design", "Design Patterns",
    "Agile", "Scrum", "Postman",
    "Unit Testing", "Pytest", "JUnit",
    "Selenium", "Playwright",

    # Embedded Systems and Electronics
    "Embedded C", "Embedded Systems",
    "Verilog", "VHDL", "MATLAB", "Simulink",
    "Arduino", "Raspberry Pi", "IoT",
    "Microcontrollers", "8051", "PCB Design",
    "Digital Electronics", "Control Systems",
    "Signal Processing",

    # Cybersecurity and Networking
    "Cybersecurity", "Computer Networks",
    "TCP/IP", "Network Security",
    "Ethical Hacking", "Wireshark",
]


SKILL_ALIASES = {
    "Artificial Intelligence": ["AI"],
    "Machine Learning": ["ML"],
    "Deep Learning": ["DL"],
    "Natural Language Processing": ["NLP"],
    "Generative AI": ["GenAI", "Gen AI"],
    "Large Language Models": ["LLM", "LLMs"],
    "Scikit-learn": ["sklearn", "scikit learn"],
    "JavaScript": ["JS"],
    "TypeScript": ["TS"],
    "React": ["React.js", "ReactJS"],
    "Node.js": ["NodeJS", "Node JS"],
    "Express.js": ["ExpressJS"],
    "PostgreSQL": ["Postgres"],
    "REST API": ["REST APIs", "RESTful API", "RESTful APIs"],
    "AWS": ["Amazon Web Services"],
    "Azure": ["Microsoft Azure"],
    "Google Cloud": ["GCP", "Google Cloud Platform"],
    "Power BI": ["PowerBI"],
    "Excel": ["Microsoft Excel", "MS Excel"],
    "OOP": ["OOPs", "Object Oriented Programming",
            "Object-Oriented Programming"],
    "Data Structures": ["DSA"],
    "Algorithms": ["DSA"],
    "IoT": ["Internet of Things"],
    "RAG": ["Retrieval Augmented Generation",
            "Retrieval-Augmented Generation"],
    "ETL": ["Extract Transform Load"],
}


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        pages = [page.get_text() for page in doc]

    return "\n".join(pages).replace("\x00", "").strip()


def skill_exists(skill: str, text: str) -> bool:
    pattern = (
        r"(?<![A-Za-z0-9_])"
        + re.escape(skill)
        + r"(?![A-Za-z0-9_])"
    )

    # Prevent C from matching C++ or C#
    if skill == "C":
        pattern += r"(?![+#])"

    # Single-letter skills require case-sensitive matching
    flags = 0 if skill in {"C", "R"} else re.IGNORECASE

    return bool(re.search(pattern, text, flags=flags))


def extract_skills(text: str) -> list[str]:
    found = []

    for skill in SKILLS:
        aliases = SKILL_ALIASES.get(skill, [])
        search_terms = [skill] + aliases

        if any(skill_exists(term, text) for term in search_terms):
            found.append(skill)

    return found