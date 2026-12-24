"""Public GitHub activity. The same reader runs with or without an Actions token."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
from time import sleep
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

LOGIN = "omer6167"
API = "https://api.github.com/"
CALENDAR = f"https://github.com/users/{LOGIN}/contributions"
DAY = timedelta(days=1)


def download(url, cache_name):
    cache = os.getenv("PROFILE_CACHE")
    if cache:
        path = Path(cache) / cache_name
        if path.exists():
            return path.read_text(encoding="utf-8-sig")
    headers = {"User-Agent": "omer6167-profile", "Accept-Language": "en-US"}
    if url.startswith(API) and os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=25) as response:
                data = response.read().decode("utf-8-sig")
            if cache:
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_text(data, encoding="utf-8")
            return data
        except OSError:
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def api(endpoint, name):
    return json.loads(download(API + endpoint, name + ".json"))


def read_days(html):
    cells = {}
    for tag in re.findall(r'<td\b[^>]*data-date="[^"]+"[^>]*>', html):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        cells[attrs['id']] = date.fromisoformat(attrs['data-date'])
    days = {}
    for key, number in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html):
        if key in cells:
            days[cells[key]] = int(number.replace(",", "")) if number != "No" else 0
    if not days or len(days) != len(cells):
        raise ValueError("Incomplete GitHub calendar. Keeping the previous illustrations.")
    return days


def history(year):
    return read_days(download(f"{CALENDAR}?from={year}-01-01&to={year}-12-31", f"{year}.html"))


def account():
    person = api(f"users/{LOGIN}", "user")
    recent = read_days(download(CALENDAR, "calendar.html"))
    if len(recent) < 365:
        raise ValueError("Short contribution calendar")
    start = date.fromisoformat(person["created_at"][:10])
    end = max(recent)
    days = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for year in pool.map(history, range(start.year, min(recent).year + 1)):
            days.update(year)
    days.update(recent)
    counts = [days[start + DAY * i] for i in range((end-start).days + 1)]
    return person, start, end, counts


def contribution_stats(counts):
    best = streak = previous = 0
    for n in counts:
        previous, streak = streak, streak+1 if n else 0
        best = max(best, streak)
    # Today is still open, so the streak through yesterday still counts.
    return dict(total=sum(counts), best=best, current=streak or previous,
                year=sum(counts[-365:]), active=sum(n>0 for n in counts[-365:]))


def languages(repo):
    name = quote(repo["name"], safe="")
    return api(f"repos/{LOGIN}/{name}/languages", "language-" + name)


def public_stats(person, end):
    repos = []
    page = 1
    while True:
        batch = api(f"users/{LOGIN}/repos?per_page=100&type=owner&page={page}",
                    "repos" if page == 1 else f"repos{page}")
        repos.extend(r for r in batch if not r["private"] and not r["fork"])
        if len(batch) < 100:
            break
        page += 1
    langs = Counter()
    with ThreadPoolExecutor(max_workers=3) as pool:
        for entry in pool.map(languages, repos):
            langs.update(entry)
    if not langs:
        raise ValueError("No language data")
    metrics = dict(followers=person["followers"], stars=sum(r["stargazers_count"] for r in repos),
                   repos=len(repos), langs=langs.most_common())
    for name, kind, query in [
        ("commits", "commits", f"author:{LOGIN} author-date:{end-DAY*364}..{end}"),
        ("prs", "issues", f"author:{LOGIN} type:pr"),
        ("issues", "issues", f"author:{LOGIN} type:issue"),
    ]:
        result = api("search/" + kind + "?" + urlencode({"q":query, "per_page":1}), name)
        if result.get("incomplete_results"):
            raise ValueError("Partial GitHub search")
        metrics[name] = result["total_count"]
    return metrics


if __name__ == "__main__":
    person, start, end, counts = account()
    print(start, end, contribution_stats(counts))
    print(public_stats(person, end))
