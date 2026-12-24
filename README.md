# MarkdownReady Documentation

Source of https://savanna5593.github.io/markdownready-docs/ — user manuals and technical whitepapers for the MarkdownReady series (Doc / Email / Media / Archive / Mask), in Japanese and English.

## Update

1. Edit the master Markdown in `../_DOCS/src/<app>/{manual,whitepaper}.{ja,en}.md` (same source as the PDF manuals).
2. `python sync_docs.py` — copies them into `docs/` (front matter → heading, GitHub alerts → admonitions).
3. Preview: `mkdocs serve`
4. Commit and push to `main`. GitHub Actions builds and deploys the site.
