"""Copy the manuals / whitepapers from ../_DOCS/src into docs/ for MkDocs.

Single source: edit _DOCS/src/<app>/{manual,whitepaper}.{ja,en}.md, then run
    python sync_docs.py
and commit docs/. GitHub Actions builds and deploys the site on push.

Conversions:
- front matter (title/subtitle/version/date) -> page title + H1 + version line
- GitHub alerts (> [!note] ...) -> MkDocs admonitions (!!! note)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / "_DOCS" / "src"
OUT = HERE / "docs"
APPS = ("doc", "email", "media", "archive", "mask")
PDF_APPS = ("doc", "email")  # only these have a BOOTH ZIP with PDFs
KINDS = ("manual", "whitepaper")
LANGS = ("ja", "en")
ALERT = {"note": "note", "tip": "tip", "important": "info", "warning": "warning", "caution": "danger"}
LABEL = {
    "ja": {"version": "対象バージョン", "date": "更新日", "pdf": "PDF 版は BOOTH の無料版・体験版 ZIP の docs フォルダーに同梱しています（このページが最新です）。"},
    "en": {"version": "Version", "date": "Updated", "pdf": "A PDF edition ships in the docs folder of the free/trial ZIP on BOOTH (this page is the latest)."},
}


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if text.startswith("---"):
        end = text.index("\n---", 3)
        for line in text[3:end].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        text = text[end + 4:].lstrip("\n")
    return meta, text


def convert_alerts(body: str) -> str:
    out: list[str] = []
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!(\w+)\]\s*(.*)$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = ALERT.get(m.group(1).lower(), "note")
        content = [m.group(2)] if m.group(2) else []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            content.append(re.sub(r"^>\s?", "", lines[i]))
            i += 1
        out.append(f"!!! {kind}")
        out.append("")
        out.extend(("    " + c) if c.strip() else "" for c in content)
        out.append("")
    return "\n".join(out) + "\n"


def convert(text: str, lang: str, pdf: bool) -> str:
    meta, body = split_front_matter(text)
    title = meta.get("title", "")
    head = [f"---\ntitle: {title}\n---\n", f"# {title}\n"]
    if meta.get("subtitle"):
        head.append(f"**{meta['subtitle']}**\n")
    bits = []
    if meta.get("version"):
        bits.append(f"{LABEL[lang]['version']}: {meta['version']}")
    if meta.get("date"):
        bits.append(f"{LABEL[lang]['date']}: {meta['date']}")
    if bits:
        note = f"<br>{LABEL[lang]['pdf']}" if pdf else ""
        head.append("<small>" + " ・ ".join(bits) + note + "</small>\n")
    return "\n".join(head) + "\n" + convert_alerts(body)


def main() -> int:
    n = 0
    for app in APPS:
        for kind in KINDS:
            for lang in LANGS:
                src = SRC / app / f"{kind}.{lang}.md"
                if not src.exists():
                    print(f"skip (missing): {src}")
                    continue
                dst = OUT / app / f"{kind}.{lang}.md"
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(convert(src.read_text(encoding="utf-8"), lang, app in PDF_APPS), encoding="utf-8", newline="\n")
                n += 1
    print(f"synced {n} pages from {SRC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
