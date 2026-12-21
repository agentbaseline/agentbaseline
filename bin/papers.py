"""The papers this repository publishes as PDFs, and where each one's files live.

One table, read by bin/build-pdf (what to render, and where), and by
bin/check-pdf-current and bin/check-pdf-reproducible (what to hold the committed
artifacts to). The checks used to name static/whitepaper.pdf and its manifest in
their own constants; a second paper with a second copy of those constants in each
script is how a check ends up guarding one artifact while the other drifts.

`required` says what an absent artifact means. A published paper is required: the
site links its PDF only through fileExists-guarded templates, so a checkout
without it renders no dead link, and every gate still passes while all five links
to it quietly leave the site. A paper is optional only while it has never been
built. A missing PDF is a defect for a published paper, and a PDF that is present
is held to its source.

A reference architecture also names `contributors` (the consent record its byline
is checked against) and `page` (its page on the site, whose `kicker` and `subject`
the PDF's cover prints, so the cover and the page say the same thing in one
place). The white paper has neither: it carries its own cover.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

PAPERS = {
    "whitepaper": {
        "src": ROOT / "whitepaper" / "whitepaper.md",
        "out": ROOT / "static" / "whitepaper.pdf",
        "provenance": ROOT / "whitepaper" / "pdf.provenance.json",
        "work": ROOT / "whitepaper" / ".build",
        "required": True,
    },
    "software-factory": {
        "src": ROOT / "software-factory" / "software-factory.md",
        "out": ROOT / "static" / "software-factory.pdf",
        "provenance": ROOT / "software-factory" / "pdf.provenance.json",
        "work": ROOT / "software-factory" / ".build",
        "contributors": ROOT / "software-factory" / "contributors.yaml",
        "page": ROOT / "content" / "reference-architecture" / "software-factory.md",
        "keywords": "Agent Baseline; software factory; reference architecture; "
                    "AI agents; agent security",
        "required": True,
    },
    "secure-business-agents": {
        "src": ROOT / "secure-business-agents" / "secure-business-agents.md",
        "out": ROOT / "static" / "secure-business-agents.pdf",
        "provenance": ROOT / "secure-business-agents" / "pdf.provenance.json",
        "work": ROOT / "secure-business-agents" / ".build",
        "contributors": ROOT / "secure-business-agents" / "contributors.yaml",
        "page": ROOT / "content" / "reference-architecture" / "secure-business-agents.md",
        "keywords": "Agent Baseline; business agents; reference architecture; "
                    "AI agents; agent security",
        "required": True,
    },
}

DEFAULT = "whitepaper"
