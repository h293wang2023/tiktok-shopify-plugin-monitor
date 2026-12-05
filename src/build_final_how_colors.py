"""Three color versions of the How it works page, for the owner to compare (design review 1.4, Dec 4, 2026).

The page colors its parts by meaning: monthly report, Ask AI chatbot, testing. The current tints are the
Overview KPI card tints (mint = App Store page check, lilac = negative reviews, pale amber = month rating),
so the same color means two things across pages. Versions:

  a  Keep the current tints and record them as a How-it-works-only exception in the design standards.
  b  Gray panels (surface-subtle) everywhere; only the black "Monthly report" / "Ask AI chatbot" tags on
     the two flow rows say which part is which.
  c  Three new pale tints used nowhere else on the site: pale lime = monthly report, pale blue = Ask AI,
     pale stone = testing. New colors outside Creator Commerce, for the owner to approve.

Only colors change; layout and copy are the How it works page as built by build_final_how_flows.py.

Usage:
  python src/build_final_how_colors.py <How it works board .dc.html> <out .dc.html> <a|b|c>
"""
import sys

PANELS_M = ".hv .hv-m,.fl-lane-m"
PANELS_A = ".hv .hv-a,.fl-lane-a"

CSS = {
    "a": "",
    "b": f"""
/* Color version b (design review 1.4): gray panels, the tags carry the meaning. */
{PANELS_M},{PANELS_A},.ev-dev{{background:var(--surface-subtle);border-color:var(--line)}}
""",
    "c": f"""
/* Color version c (design review 1.4): three new tints used nowhere else on the site. */
{PANELS_M}{{background:#F1F7E3;border-color:#DDEBBF}}
{PANELS_A}{{background:#EAF2FD;border-color:#D2E2F8}}
.ev-dev{{background:#F5F1EA;border-color:#E5DCCD}}
""",
}


def build(app, v):
    css = CSS[v]
    if not css:
        return app
    assert "</style>\n" in app
    return app.replace("</style>\n", css.lstrip("\n") + "</style>\n", 1)


if __name__ == "__main__":
    app = open(sys.argv[1]).read()
    open(sys.argv[2], "w").write(build(app, sys.argv[3]))
    print("wrote", sys.argv[2])
