import re

import pymupdf

SKILLS = [
    "Java", "Spring Boot", "Spring", "Hibernate", "JDBC", "Python", "FastAPI",
    "Flask", "Django", "SQL", "MySQL", "PostgreSQL", "MongoDB", "HTML", "CSS",
    "JavaScript", "TypeScript", "React", "Node.js", "REST API", "Git", "GitHub",
    "Docker", "C++", "C#", "Embedded C", "Verilog", "VHDL", "MATLAB", "Arduino",
    "Raspberry Pi", "IoT", "Machine Learning", "Data Structures", "Algorithms",
    "OOP", "Linux", "Postman", "Tailwind CSS", "Bootstrap",
]


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        pages = [page.get_text() for page in doc]

    # PostgreSQL text columns cannot contain NUL characters
    return "\n".join(pages).replace("\x00", "").strip()


def extract_skills(text: str) -> list[str]:
    found = []

    for skill in SKILLS:
        # not preceded/followed by a letter or digit, so "Java" won't match "JavaScript"
        pattern = r"(?<![A-Za-z0-9])" + re.escape(skill) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text, flags=re.IGNORECASE):
            found.append(skill)

    return found