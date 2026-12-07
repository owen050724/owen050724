#!/usr/bin/env python3
"""Build the GitHub profile README from profile.json."""

from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]


def render_readme(data):
    rows = []
    totals = {"published": 0, "reserved": 0}
    highlights = []
    for finding in data["findings"]:
        project = finding["project"]
        if "highlight" in finding:
            highlights.append(f'- **{project}** — {finding["highlight"]}')
        for status in totals:
            identifiers = finding.get(status, [])
            if identifiers:
                totals[status] += len(identifiers)
                rows.append(f'| {project} | {status.title()} | {", ".join(identifiers)} |')

    records = "\n".join(rows)
    selected = "\n".join(highlights)
    paper = data["paper"]
    honor = data["honor"]
    return f'''<!-- Edit profile.json and run python3 scripts/render-profile.py to regenerate this README. -->

# <img src="./assets/monogram.svg" alt="" width="36" height="36"> {data["name"]} · {data["korean_name"]}

{data["intro"]} {data["focus"]}

[Email](mailto:{data["email"]}) · [LinkedIn]({data["linkedin"]})

## Vulnerability research

My work across {data["coverage"]} products and workspaces has led to **{data["outcomes"]} vendor-confirmed outcomes**. Of these, {sum(totals.values())} have CVE identifiers ({totals["published"]} published, {totals["reserved"]} reserved).

{selected}

<details>
<summary>CVE records by project · {data["as_of"]}</summary>

| Project | Status | CVE identifiers |
| --- | --- | --- |
{records}

{data["other_outcomes"]}

</details>

## Paper and awards

**{paper["title"]}**

{paper["recognition"]}, {paper["venue"]}. [Conference proceedings]({paper["url"]})

**{honor["title"]}**

{honor["recognition"]}. [Official team results]({honor["url"]})

## At SeoulTech

{data["community"]}
'''


if __name__ == "__main__":
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    (ROOT / "README.md").write_text(render_readme(profile), encoding="utf-8")
