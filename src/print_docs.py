"""Make printable PDFs of the PRD, the experiment report and an experiment's classifier prompt.

Markdown is turned into styled HTML, then printed to A4 PDF with headless Google Chrome.
Output goes to docs/print/ (not tracked in git; re-run after the sources change).

Usage:
  python src/print_docs.py                  # PRD + experiment report + C1 prompt
  python src/print_docs.py --experiment C2  # PRD + C2 prompt
  python src/print_docs.py --draft          # also the current draft prompt
"""

import argparse
import html
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).parent.parent
OUT_DIR = ROOT / "docs" / "print"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 16mm 15mm 18mm; }
body { font: 10pt/1.45 -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1d1d1f; }
h1 { font-size: 19pt; margin: 0 0 4pt; }
h2 { font-size: 13.5pt; margin: 16pt 0 5pt; border-bottom: 1px solid #ccc; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; }
h2, h3 { break-after: avoid; }
p, li { orphans: 3; widows: 3; }
ul, ol { padding-left: 16pt; margin: 4pt 0; }
li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 8.6pt; }
th, td { border: 1px solid #bbb; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #eef1f6; }
thead:has(th:empty) { display: none; }
tr { break-inside: avoid; }
code { font: 8.8pt Menlo, monospace; background: #f3f3f3; padding: 0 2pt; border-radius: 2pt; }
pre { font: 8.4pt/1.35 Menlo, monospace; background: #f6f6f6; padding: 6pt; white-space: pre-wrap; }
.meta { color: #555; font-size: 8.8pt; margin-bottom: 12pt; }
.box { border: 1px solid #ccc; background: #fafafa; padding: 6pt 8pt; margin: 8pt 0 12pt; font-size: 9pt; }
"""


def normalize_lists(md_text: str) -> str:
    """Python-Markdown needs a blank line before a list and 4-space nesting; the sources use
    GitHub style (no blank line, 2-space nesting), which renders lists as run-on paragraphs."""
    out = []
    for line in md_text.splitlines():
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        is_item = re.match(r"([-*]|\d+\.) ", stripped) is not None
        if is_item and indent:
            line = " " * (indent * 2) + stripped
        if is_item and out and out[-1].strip() and not re.match(r"\s*([-*]|\d+\.) ", out[-1]) \
                and not out[-1].startswith((" ", "|")):
            out.append("")
        out.append(line)
    return "\n".join(out)


def to_pdf(md_text: str, title: str, out_name: str, header_html: str = "") -> Path:
    # Escapes left by the Google Docs export: Python-Markdown doesn't treat "~" as escapable,
    # and "\<word>" would be swallowed as an HTML tag.
    md_text = md_text.replace("\\~", "~").replace("\\<", "&lt;")
    body = markdown.markdown(normalize_lists(md_text),
                             extensions=["tables", "fenced_code", "sane_lists"])
    page = (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{header_html}{body}</body></html>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / out_name
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(page)
        html_path = f.name
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", f"file://{html_path}"],
                   check=True, capture_output=True)
    Path(html_path).unlink()
    print(f"Wrote {out}")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--experiment", default="C1")
    parser.add_argument("--draft", action="store_true",
                        help="also print the prompt as it would be built now, before any run")
    args = parser.parse_args()
    today = date.today().strftime("%b %-d, %Y")

    prd = (ROOT / "docs" / "PRD.md").read_text()
    to_pdf(prd, "PRD", "PRD.pdf", f"<div class='meta'>Printed {today} from docs/PRD.md</div>")
    report = (ROOT / "eval" / "classification_experiment_report.md").read_text()
    to_pdf(report, "Experiment report", "experiment-report.pdf",
           f"<div class='meta'>Printed {today} from eval/classification_experiment_report.md</div>")

    exp_dir = ROOT / "eval" / "experiments" / args.experiment
    cfg = dict(line.split(": ", 1) for line in (exp_dir / "config.txt").read_text().splitlines()
               if ": " in line)
    header = (
        f"<h1>Classifier prompt — {html.escape(args.experiment)}</h1>"
        f"<div class='meta'>Printed {today} from eval/experiments/{html.escape(args.experiment)}/prompt.txt</div>"
        "<div class='box'>"
        f"<b>Model:</b> {html.escape(cfg.get('model', ''))} &nbsp; "
        f"<b>Prompt version:</b> {html.escape(cfg.get('prompt_version', ''))} &nbsp; "
        f"<b>Hash:</b> {html.escape(cfg.get('prompt_hash', ''))} &nbsp; "
        f"<b>Effort:</b> {html.escape(cfg.get('effort', ''))}<br>"
        "This is the system prompt sent to the model, generated from docs/categories_v3.md by "
        "src/classify.py. Each review is sent separately as "
        "<code>&lt;review id=\"…\"&gt;text&lt;/review&gt;</code>, and the answer must match the "
        "output schema: has_problem, categories (IDs from the list), is_english, language, "
        "translation.</div>"
    )
    prompt = (exp_dir / "prompt.txt").read_text()
    # The prompt's top-level "#" headings become section headings under the page title.
    prompt = prompt.replace("\n# ", "\n## ").replace("\n## Area: ", "\n### Area: ")
    to_pdf(prompt, f"Prompt {args.experiment}", f"prompt-{args.experiment}.pdf", header)

    if args.draft:
        import hashlib
        import sys
        sys.path.insert(0, str(Path(__file__).parent))
        from classify import build_prompt
        draft = build_prompt()
        draft_hash = hashlib.sha256(draft.encode()).hexdigest()[:12]
        draft_header = (
            "<h1>Classifier prompt — current draft</h1>"
            f"<div class='meta'>Printed {today}, built from docs/categories_v3.md and "
            "src/classify.py as they are now. Not yet run.</div>"
            f"<div class='box'><b>Hash:</b> {draft_hash}. Rules are numbered so changes can be "
            "referred to by number; the numbers come from docs/categories_v3.md.</div>"
        )
        draft = draft.replace("\n# ", "\n## ").replace("\n## Area: ", "\n### Area: ")
        to_pdf(draft, "Prompt draft", "prompt-draft.pdf", draft_header)


if __name__ == "__main__":
    main()
