import asyncio
from app.services.adzuna_service import fetch_jobs


async def main():
    try:
        jobs = await fetch_jobs(
            title="Java Developer",
            location="Hyderabad",
            results_per_page=5
        )

        print(f"Jobs found: {len(jobs)}")

        for job in jobs:
            print("-" * 40)
            print("Title:", job["job_title"])
            print("Company:", job["company_name"])
            print("Location:", job["location"])

    except RuntimeError as error:
        print("Error:", error)


if __name__ == "__main__":
    asyncio.run(main())