from time import monotonic
from copy import deepcopy


CACHE_TTL = 300  # 5 minutes
MAX_CACHE_SIZE = 100

job_cache = {}


def get_cached_jobs(key):
    cached = job_cache.get(key)

    if cached is None:
        return None

    if monotonic() >= cached["expires_at"]:
        job_cache.pop(key, None)
        return None

    return deepcopy(cached["jobs"])


def cache_jobs(key, jobs, ttl=CACHE_TTL):
    now = monotonic()

    # Remove expired entries
    for old_key in list(job_cache):
        if job_cache[old_key]["expires_at"] <= now:
            job_cache.pop(old_key, None)

    # Limit memory usage
    if key not in job_cache:
        if len(job_cache) >= MAX_CACHE_SIZE:
            job_cache.pop(next(iter(job_cache)))

    job_cache[key] = {
        "jobs": deepcopy(jobs),
        "expires_at": now + ttl
    }