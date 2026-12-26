"""Refresh the skyline independently of the public activity data."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import argparse
import json
import shutil
import sys
from xml.etree import ElementTree
from activity import account, contribution_stats, public_stats
from draw import dashboard, route, typing, compact

ROOT = Path(__file__).resolve().parents[1]
THEMES = ("light","dark")


def scene(hour):
    return "day" if 7 <= hour < 17 else "sunset" if 17 <= hour < 20 else "night"


def save_svg(path, content):
    ElementTree.fromstring(content)
    path.write_text(content,encoding="utf-8")


def render(target, hour, seed=False):
    target.mkdir(parents=True, exist_ok=True)
    period = scene(hour)
    # Both PNG URLs show the same portrait. Keep the legacy GIFs for existing links.
    for theme in THEMES:
        shutil.copyfile(ROOT/"assets"/f"istanbul-{period}.png", target/f"istanbul-{theme}.png")
        shutil.copyfile(ROOT/"assets"/"sky"/f"{period}-{theme}.gif", target/f"istanbul-{theme}.gif")
        if seed:
            for still in (False,True):
                suffix="-still" if still else ""
                save_svg(ROOT/"assets"/f"typing-{theme}{suffix}.svg",typing(theme,still))
    base = ROOT/"assets"/"initial"
    if not seed:
        for file in base.glob("*.svg"):
            if not (target/file.name).exists():
                shutil.copyfile(file,target/file.name)
    try:
        person, start, end, counts=account()
        stats=contribution_stats(counts)
        stats["end"]=end.strftime("%d %b %Y")
        for theme in THEMES:
            for still in (False,True):
                suffix="-still" if still else ""
                save_svg(target/f"ride-{theme}{suffix}.svg",route(theme,counts,end,still))
        stats.update(public_stats(person,end))
        for theme in THEMES:
            save_svg(target/f"stats-{theme}.svg",dashboard(theme,stats))
            save_svg(target/f"stats-{theme}-small.svg",compact(theme,stats))
        print(json.dumps(stats))
    except Exception as exc:
        if seed:
            raise
        print(f"::warning::Could not update all activity data. Using last available files ({type(exc).__name__}).")
        return False
    return True


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("output",type=Path)
    cli.add_argument("--seed",action="store_true",help="Prepare the first offline snapshot and the intro")
    opts=cli.parse_args()
    ok=render(opts.output,datetime.now(ZoneInfo("Europe/Istanbul")).hour,opts.seed)
    if not ok:
        sys.exit(1)
