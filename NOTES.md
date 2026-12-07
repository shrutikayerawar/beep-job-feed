# Notes

- **What broke:** `min_years` used `nums[-1]` (max years) instead of `nums[0]`, filtering out `"0-2 yrs"` and `"1-3 years"` posts. `normalize_city` missed uppercase aliases like `"PUNE"`/`"Bangalore"`, and `dedupe` was case-sensitive and failed on URLs with `?utm_source=feed`.
- **What changed:** Lowercased input before `CITY_ALIASES` lookup in `normalize_city`, switched `min_years` to `nums[0]`, and updated `dedupe` to normalize case, city aliases, and strip URL query parameters.
- **Added:** Implemented `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` (sorted newest first) and built `app.py` exposing `GET /jobs` using Python's standard library `http.server`.
- **What I threw away / skipped:** Skipped external web frameworks (FastAPI/Flask) and pagination to keep the solution zero-dependency within the 60–90 minute limit.
