#!/usr/bin/env python3
"""Regenerate the continuous profile artwork and README with Python 3."""

from html import escape
import json
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
INK = "#171a19"
IVORY = "#f2f1e9"
MUTED = "#c1c6bf"
ACCENT = "#c5daa0"
FONT = "Arial, Helvetica, Apple SD Gothic Neo, Noto Sans KR, sans-serif"
SERIF = "Georgia, Times New Roman, serif"


def wrapped_lines(text, width, size, bold):
    # Slightly overestimate glyph widths to leave room for platform font fallbacks.
    def units(char):
        if unicodedata.east_asian_width(char) in ("W", "F"):
            return 1.0
        if char in "MWmw@%":
            return .88
        if char in "ijlI.,:;'!| ":
            return .31
        return .72 if char.isupper() else .57

    line = ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        estimated = sum(map(units, candidate)) * size * (1.05 if bold else 1)
        if line and estimated > width:
            yield line
            line = word
        else:
            line = candidate
    if line:
        yield line


class Canvas:
    def __init__(self, width):
        self.width = width
        self.mobile = width == 390
        self.margin = 24 if self.mobile else 52
        self.y = self.margin
        self.elements = []
        self.transcript = []

    def text(self, value, size, color=IVORY, *, bold=False, family=FONT, gap=0):
        available = self.width - 2 * self.margin
        self.transcript.append(value)
        for line in wrapped_lines(value, available, size, bold):
            baseline = self.y + size
            self.elements.append(
                f'<text x="{self.margin}" y="{baseline:.1f}" font-family="{family}" '
                f'font-size="{size}" font-weight="{700 if bold else 400}" '
                f'fill="{color}">{escape(line)}</text>'
            )
            self.y += size * 1.38
        self.y += gap

    def section(self, title):
        self.y += 16
        self.elements.append(
            f'<path d="M{self.margin} {self.y:.1f}H{self.width - self.margin}" '
            'stroke="#444944"/>'
        )
        self.y += 16
        self.text(title, 16, ACCENT, bold=True, gap=12)

    def save(self, name, title):
        height = round(self.y + self.margin)
        description = escape(" ".join(self.transcript))
        body = "\n".join(self.elements)
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{height}" viewBox="0 0 {self.width} {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title>
<desc id="description">{description}</desc>
<rect width="100%" height="100%" rx="12" fill="{INK}"/>
{body}
</svg>
'''
        (ASSETS / name).write_text(svg, encoding="utf-8")


def render_image(data, width):
    canvas = Canvas(width)
    body = 17 if canvas.mobile else 20
    canvas.text(data["role"], 16, ACCENT, bold=True)
    canvas.text(data["name"], 46 if canvas.mobile else 62, family=SERIF)
    canvas.text(data["korean_name"], 18, MUTED, gap=15)
    canvas.text(data["intro"], body, gap=8)
    canvas.text(data["focus"], body, MUTED, gap=4)

    canvas.section("Vulnerability research")
    published = sum(len(row.get("published", [])) for row in data["findings"])
    reserved = sum(len(row.get("reserved", [])) for row in data["findings"])
    canvas.text(f'{data["outcomes"]} vendor-confirmed outcomes', 22 if canvas.mobile else 29, bold=True)
    canvas.text(f'{published + reserved} CVE identifiers ({published} published, {reserved} reserved)', body, MUTED, gap=16)
    for row in data["findings"]:
        if "highlight" in row:
            canvas.text(row["project"], body, bold=True)
            canvas.text(row["highlight"], body, MUTED, gap=12)

    canvas.section("Paper & recognition")
    paper = data["paper"]
    canvas.text(paper["title"], 22 if canvas.mobile else 28, family=SERIF, gap=4)
    canvas.text(paper["recognition"], body)
    canvas.text(paper["venue"], body, MUTED, gap=16)
    canvas.text(data["honor"]["title"], body, bold=True)
    canvas.text(data["honor"]["recognition"], body, MUTED, gap=4)

    canvas.section("At SeoulTech")
    canvas.text(data["community"], body)
    filename = "profile-mobile.svg" if canvas.mobile else "profile.svg"
    canvas.save(filename, data["name"] + " · " + data["role"])
    return " ".join(canvas.transcript)


def render_readme(data, transcript):
    rows = []
    for item in data["findings"]:
        for status in ("published", "reserved"):
            ids = item.get(status, [])
            if ids:
                rows.append(f'| {item["project"]} | {status.title()} | {", ".join(ids)} |')
    records = "\n".join(rows)
    return f'''<!-- Edit profile.json and run python3 scripts/render-profile.py to update this profile. -->

<picture>
  <source media="(max-width: 600px)" srcset="./assets/profile-mobile.svg">
  <img src="./assets/profile.svg" width="100%" alt="{escape(transcript, quote=True)}">
</picture>

[Email](mailto:{data["email"]}) · [LinkedIn]({data["linkedin"]}) · [Conference proceedings]({data["paper"]["url"]}) · [KDFS team results]({data["honor"]["url"]})

<details>
<summary>Research record · {data["as_of"]}</summary>

| Project | CVE status | Identifiers |
| --- | --- | --- |
{records}

My research covered {data["coverage"]} products and workspaces. {data["other_outcomes"]}

</details>
'''


def main():
    data = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    transcript = render_image(data, 860)
    render_image(data, 390)
    (ROOT / "README.md").write_text(render_readme(data, transcript), encoding="utf-8")


if __name__ == "__main__":
    main()
