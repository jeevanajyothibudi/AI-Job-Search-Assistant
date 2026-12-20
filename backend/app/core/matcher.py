from app.core.resume_parser import extract_skills


def calculate_match(job_description: str, resume_skills: list[str]) -> dict:
    job_skills = extract_skills(job_description or "")

    resume_set = {s.lower() for s in resume_skills}

    matched = [s for s in job_skills if s.lower() in resume_set]
    missing = [s for s in job_skills if s.lower() not in resume_set]

    if job_skills:
        score = round(len(matched) / len(job_skills) * 100)
    else:
        score = 0

    return {
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "match_score": score,
    }