from app.services.job_filter import filter_jobs

jobs = [
    {
        "job_title": "Java Developer Fresher",
        "job_description": "Fresh graduates are welcome."
    },
    {
        "job_title": "Senior Java Full Stack Developer",
        "job_description": "Java and Spring Boot."
    },
    {
        "job_title": "Software Developer",
        "job_description": "Minimum 6-8 years of experience."
    },
    {
        "job_title": "Core Infrastructure Engineer 2",
        "job_description": "Java engineer with 1 years of experience."
    },
    {
        "job_title": "Graduate Trainee",
        "job_description": "Training will be provided."
    },
    {
        "job_title": "Software Engineer",
        "job_description": "Knowledge of Python and SQL."
    }
]

results = filter_jobs(jobs)

for job in results:
    print(
        job["job_title"],
        " --> ",
        job["experience_level"]
    )

print("\nEntry Level Jobs:")

for job in filter_jobs(jobs, "entry_level"):
    print(job["job_title"])