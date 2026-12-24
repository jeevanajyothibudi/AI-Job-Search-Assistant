
@router.post("/test-notification")
async def test_job_notification(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        not current_user.telegram_chat_id
        or not current_user.telegram_enabled
    ):
        raise HTTPException(
            status_code=400,
            detail="Connect Telegram first"
        )

    if not current_user.preferred_job_title:
        raise HTTPException(
            status_code=400,
            detail="Save job preferences first"
        )

    jobs = await fetch_mock_jobs(
        title=current_user.preferred_job_title,
        location=current_user.preferred_job_location or "",
        results_per_page=5
    )

    # Filter previously notified jobs
    jobs = get_new_jobs(db, current_user.id, jobs)

    if not jobs:
        return {
            "message": "No new jobs to notify",
            "jobs_count": 0,
            "matched_count": 0,
            "mock_mode": True
        }

    # Fetch user's resume
    resume = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.id.desc()).first()

    resume_skills = []

    if resume and resume.skills:
        resume_skills = [
            skill.strip()
            for skill in resume.skills.split(",")
            if skill.strip()
        ]

    # Calculate match scores
    for job in jobs:
        job["match_score"] = None

        if resume_skills:
            result = calculate_match(
                job.get("job_description") or "",
                resume_skills
            )

            if result["job_skills"]:
                job["match_score"] = result["match_score"]

    jobs.sort(
        key=lambda job: (
            job["match_score"]
            if job["match_score"] is not None
            else -1
        ),
        reverse=True
    )

    matched_count = sum(
        1 for job in jobs
        if job["match_score"] is not None
        and job["match_score"] >= 60
    )

    lines = [
        "🚀 AI Job Assistant",
        "",
        "🧪 TEST MODE - Demo jobs only",
        "",
        f"Hello {current_user.full_name}!",
        f"🔍 Role: {current_user.preferred_job_title}",
        f"📍 Location: {current_user.preferred_job_location or 'Any'}",
        f"📢 Demo jobs found: {len(jobs)}",
        f"🎯 Jobs with 60%+ match: {matched_count}",
        ""
    ]

    for index, job in enumerate(jobs, start=1):
        score = job["match_score"]

        match_text = (
            f"{score}%"
            if score is not None
            else "Not available"
        )

        lines.extend([
            f"{index}. {job['job_title']}",
            f"🏢 {job['company_name']}",
            f"📍 {job['location']}",
            f"🎯 Resume match: {match_text}",
            ""
        ])

    if not resume_skills:
        lines.append(
            "Upload your resume to receive match scores."
        )

    lines.append("Open AI Job Assistant to explore jobs.")

    sent = await send_telegram_message(
        current_user.telegram_chat_id,
        "\n".join(lines)
    )

    if not sent:
        raise HTTPException(
            status_code=502,
            detail="Telegram notification failed"
        )

    # Save history after successful delivery
    save_sent_jobs(db, current_user.id, jobs)

    return {
        "message": "Test notification sent successfully",
        "jobs_count": len(jobs),
        "matched_count": matched_count,
        "mock_mode": True
    }
