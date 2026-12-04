"""Deployment frequency and lead time for changes (TP6, Task 9).

A deployment is a successful run of cd.yml (one per release tag).
Lead time of a commit = end of the run that deployed it - commit time.
"""

import json
import subprocess
from datetime import datetime
from statistics import median


def sh(*cmd: str) -> str:
    return subprocess.run(cmd, check=True, text=True, capture_output=True).stdout


def when(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


runs = json.loads(
    sh(
        "gh",
        "run",
        "list",
        "--workflow",
        "cd.yml",
        "--status",
        "success",
        "--limit",
        "100",
        "--json",
        "headBranch,updatedAt",
    )
)
deploys = sorted((when(r["updatedAt"]), r["headBranch"]) for r in runs)
leads = []
for done, tag in deploys:
    try:
        prev = sh("git", "describe", "--tags", "--abbrev=0", f"{tag}^")
        span = f"{prev.strip()}..{tag}"
    except subprocess.CalledProcessError:  # first release
        span = tag
    for stamp in sh("git", "log", "--format=%cI", span).split():
        leads.append((done - when(stamp)).total_seconds() / 3600)
    print(f"{tag}: deployed {done:%Y-%m-%d %H:%M}")
if deploys:
    days = max((deploys[-1][0] - deploys[0][0]).days, 1)
    print(f"deployment frequency: {len(deploys) / days * 7:.1f}/week")
if leads:
    print(
        f"lead time: median {median(leads):.1f} h, "
        f"max {max(leads):.1f} h ({len(leads)} commits)"
    )
