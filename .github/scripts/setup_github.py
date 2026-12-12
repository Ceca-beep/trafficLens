"""Create the TrafficLens labels, milestones and issues on GitHub.

Safe to re-run: items are matched by name or title (open or closed). Only missing ones are
created, and existing ones are never changed.

    python .github/scripts/setup_github.py --dry-run
    python .github/scripts/setup_github.py

Needs the gh CLI, logged in. Milestone text comes from docs/roadmap.md, issues from issues.json.
In issues.json, "added" marks items the roadmap calls "(added)", and "proposed" holds acceptance
criteria that the source docs do not state.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = "Ceca-beep/trafficLens"
DOCS_URL = f"https://github.com/{REPO}/blob/main/docs/"

LABELS = {
    "step-1": ("1d76db", "Peak hour from a 24-hour count"),
    "step-2": ("5319e7", "Turning movements at the T-intersection"),
    "platform": ("0e8a16", "Web platform"),
    "pipeline": ("fbca04", "Detection, tracking, counting and reports"),
    "research": ("c5def5", "Research and agent orchestration"),
    "data": ("d4c5f9", "Footage, datasets and ground truth"),
    "infra": ("bfd4f2", "Repo, CI, compute and hosting"),
    "bug": ("d73a4a", "Something isn't working"),
    "question": ("d876e3", "Further information is requested"),
}


def gh(path, payload=None):
    cmd = ["gh", "api", f"repos/{REPO}/{path}"]
    if payload is None:
        cmd += ["--paginate", "--slurp"]
    else:
        cmd += ["--method", "POST", "--input", "-"]
    done = subprocess.run(
        cmd,
        input=None if payload is None else json.dumps(payload),
        capture_output=True,
        check=False,
        encoding="utf-8",
    )
    if done.returncode:
        raise SystemExit(f"gh failed on {path}: {done.stderr or done.stdout}")
    result = json.loads(done.stdout)
    return [item for page in result for item in page] if payload is None else result


def read_milestones():
    """Return {"M0": {"title", "description"}} from the numbered items in the roadmap."""
    milestones, phase, current = {}, "", None
    text = (ROOT / "docs/roadmap.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("#"):
            phase, current = line.lstrip("# "), None
        elif match := re.match(r"\d+\. \*\*((M\d) — .+?)\*\*(.*)", line):
            title, key, note = match.groups()
            note = note.replace("*", "").strip()
            current = {"title": title, "description": f"{phase} {note}".strip() + "\n"}
            milestones[key] = current
        elif current and line.strip().startswith("- "):
            current["description"] += "\n" + line.strip()
    return milestones


def anchors(doc):
    headings = re.findall(
        r"^#+ (.+)$", (ROOT / "docs" / doc).read_text(encoding="utf-8"), re.MULTILINE
    )
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


def issue_body(issue):
    lines = []
    if issue.get("added"):
        lines += [
            "> **(added)** A suggestion beyond the original plan, as marked in the Roadmap.",
            "",
        ]
    lines += ["## Goal", "", issue["goal"], "", "## Acceptance criteria", ""]
    lines += [f"- [ ] {item}" for item in issue.get("criteria", [])]
    lines += [f"- [ ] *(proposed)* {item}" for item in issue.get("proposed", [])]
    if issue.get("proposed"):
        lines += ["", "*(proposed)* = not stated in the source docs. Edit freely."]
    if issue.get("questions"):
        lines += ["", "## Open questions", ""] + [f"- {item}" for item in issue["questions"]]
    lines += ["", "## Source", ""]
    for name, target in issue["sources"].items():
        doc, anchor = target.split("#")
        if anchor not in anchors(doc):
            raise SystemExit(f"{issue['title']}: no heading for {target}")
        lines.append(f"- [{name}]({DOCS_URL}{target})")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print what would be created")
    dry_run = parser.parse_args().dry_run

    # Build and check everything before the first write.
    milestones = read_milestones()
    if list(milestones) != [f"M{n}" for n in range(10)]:
        raise SystemExit(f"Expected M0-M9 in docs/roadmap.md, found {list(milestones)}")
    issues = json.loads((HERE / "issues.json").read_text(encoding="utf-8"))
    if len({issue["title"] for issue in issues}) != len(issues):
        raise SystemExit("Duplicate issue titles in issues.json")
    for issue in issues:
        if unknown := set(issue["labels"]) - set(LABELS):
            raise SystemExit(f"{issue['title']}: unknown labels {unknown}")
        issue["body"] = issue_body(issue)

    created = skipped = 0

    def create(kind, name, path, payload):
        nonlocal created
        created += 1
        result = {"number": 0} if dry_run else gh(path, payload)
        print(f"{'would create' if dry_run else 'created'} {kind}: {name}", flush=True)
        return result

    existing = {label["name"].lower() for label in gh("labels?per_page=100")}
    for name, (color, description) in LABELS.items():
        if name in existing:
            skipped += 1
        else:
            payload = {"name": name, "color": color, "description": description}
            create("label", name, "labels", payload)

    numbers = {m["title"]: m["number"] for m in gh("milestones?state=all&per_page=100")}
    for milestone in milestones.values():
        if milestone["title"] in numbers:
            skipped += 1
        else:
            made = create("milestone", milestone["title"], "milestones", milestone)
            numbers[milestone["title"]] = made["number"]

    titles = {i["title"] for i in gh("issues?state=all&per_page=100") if "pull_request" not in i}
    for issue in issues:
        if issue["title"] in titles:
            skipped += 1
            continue
        payload = {
            "title": issue["title"],
            "body": issue["body"],
            "labels": issue["labels"],
            "milestone": numbers[milestones[issue["milestone"]]["title"]],
            "assignees": issue.get("assignees", []),
        }
        where = f"[{issue['milestone']}] {issue['title']}"
        create("issue", where, "issues", payload)

    print(f"{created} {'to create' if dry_run else 'created'}, {skipped} already there")


if __name__ == "__main__":
    main()
