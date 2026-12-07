"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _clean_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))


def dedupe(jobs):
    """Remove the same post listed twice (ignoring case, city aliases, and URL query params)."""
    seen_keys = set()
    seen_urls = set()
    out = []
    for j in jobs:
        norm_city = normalize_city(j.get("city", "")).lower()
        k = (
            j.get("company", "").strip().lower(),
            j.get("title", "").strip().lower(),
            norm_city,
        )
        clean_u = _clean_url(j.get("url", ""))

        if k in seen_keys or (clean_u and clean_u in seen_urls):
            continue

        seen_keys.add(k)
        if clean_u:
            seen_urls.add(clean_u)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, role substring, and fresher status, sorted newest first."""
    cleaned = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if fresher_only:
        cleaned = [j for j in cleaned if is_fresher(j)]

    if city:
        target_city = normalize_city(city).lower()
        cleaned = [j for j in cleaned if j["city"].lower() == target_city]

    if role_contains:
        q = role_contains.strip().lower()
        cleaned = [j for j in cleaned if q in j.get("title", "").lower()]

    return sorted(cleaned, key=lambda j: j.get("posted_on", ""), reverse=True)