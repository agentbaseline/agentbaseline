#!/usr/bin/env python3
"""Secure Business Agents — its three figures, generated.

Drawn with the first paper's kit (whitepaper/figures/figkit.py) and in the
reference architectures' shared voice: a white plate, the four type voices,
structure from position and hairlines, and one colour with one meaning.

  * GUARD (the site's accent) marks what is enforced outside the agent — the
    four boundaries, and the record of what happened. Each boundary carries its
    number on the corner of the part that enforces it, and the numbers are the
    paper's: each boundary's place among the sections of "The four security
    boundaries", read when the figures are built (boundary_numbers), so
    reordering the paper renumbers every drawing.
  * WASH marks untrusted agent execution: the agent itself, wherever it runs.

The compositions are the working group's, taken from the Fifth Draft's drawings
and recorded in README.md beside this file; the Sixth draft, which this
repository publishes, carries them only as bracketed notes. Figure 1 is drawn to
the Sixth draft's example, not the Fifth's — the paper says why.

The drawing class below is this paper's. It is deliberately close to the
software factory's (software-factory/figures/build-figures.py): the two were
written against the same kit and read as one series, and the shared parts — box,
badge, node, link — are the obvious thing to lift into figkit when a fourth
paper wants them. Two copies is a thing to watch, not yet a thing to fix: the
software factory's class carries level tinting and a loop glyph this paper has
no use for, and the extraction is a change to a published paper's figures that
should be made for a reason better than symmetry.
"""
import json, math, re, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "whitepaper" / "figures"))
from figkit import Fig, C  # noqa: E402

# ── the one colour, and the wash (the software factory's values and meanings,
# so the two reference architectures' drawings cannot say the same thing in two
# colours) ───────────────────────────────────────────────────────────────────
GUARD = "#5A7A00"
WASH = "#F1F2EC"
RULE = "#8F8A7C"

# ── type, sized for the PDF column (see bin/check-figure, rule 9) ────────────
W = 720
NW = 360          # the phone composition's content width
MARGIN = 8
NAME, GLOSS, LAB, NUM = 12.5, 12.25, 12.25, 12.25
NARROW_TYPE = 12.5    # a phone composition's floor (bin/check-figure, rule 9)
LS = 0.1
PAD = 10

# A refused call is drawn stopping short of the card it never reached. The mark
# has to read as a wall on its own, because nothing under the drawing explains
# it: a short tick landing on a card's own outline reads as a clipped arrow,
# which is what it looked like before these three numbers grew.
STOP_GAP = 9      # how far short of the card the line stops
STOP_HALF = 11    # half the stop mark's length
STOP_W = 2.5

PAPER = ROOT / "secure-business-agents" / "secure-business-agents.md"


def sentence(s):
    """A card's description, capitalised. Only the first character moves, so a
    description that opens on a name keeps the name's own case."""
    return s[:1].upper() + s[1:]


def boundary_numbers(paper=PAPER):
    """Each boundary's place among the sections of "The four security
    boundaries", so the paper numbers them and these drawings follow.

    Keyed by the heading as the paper writes it, because the social card prints
    these names: lowercased keys put "containment" on the card while the paper
    and the page say Containment."""
    md = paper.read_text(encoding="utf-8")
    m = re.search(r"^# The four security boundaries$(.*?)^# ", md, re.S | re.M)
    if not m:
        sys.exit("could not find 'The four security boundaries' in the paper")
    heads = re.findall(r"^## (.+)$", m.group(1), re.M)
    if len(heads) != 4:
        sys.exit(f"expected the paper's four boundary sections, found {len(heads)}: {heads}")
    return {h.strip(): i + 1 for i, h in enumerate(heads)}


BN = boundary_numbers()

# ── what each figure says, in words ──────────────────────────────────────────
# CAPTION is each drawing's <title>; ALT is its <desc>, and the alt text the
# paper carries for the figure, so the page, the PDF and a screen reader say the
# same thing.
CAPTION = {
    1: "The rep's context travels with the request, so the rep's limit binds at the end",
    2: "Every boundary sits outside the agent",
    3: "The boundaries work together to ensure the agent only accesses the "
       "systems and data relevant to the task for the account executive",
}
ALT = {
    1: "A discount request passes from a sales rep to an AI assistant and on to a "
       "billing agent, each agent acting for the rep. Beneath the row, a band holds "
       "the rep's context: access is issued outside every agent and names the rep "
       "and the whole chain, so the 25% the rep asked for is refused as above the "
       "rep's 10% limit and 10% is applied. A record at the foot holds the rep, "
       "both agents, what was asked, what was applied, and the rule that capped it.",
    2: "One agent, untrusted and holding no secrets, runs in a container sandbox "
       "with no direct egress. The sandbox sits inside containment, and so does an "
       "egress proxy outside the container, which is the only way a call reaches "
       "anything. The proxy makes three checks in turn: the network route, against "
       "approved egress only; the agentic supply chain, which admits approved "
       "sources at build time; and identity, which looks up IAM and swaps in a "
       "scoped credential. Only then does the call reach the business systems. "
       "Inbound requests arrive from outside, and their content may be untrusted. "
       "Across the foot, observability keeps one record per run, outside the "
       "agent's reach, written by telemetry leaving containment.",
    3: "A calendar invite, untrusted input, triggers a sales agent acting for the "
       "account executive inside a sandbox holding no secrets. The agent loads only "
       "reviewed, pinned skills from the registry, and reaches the CRM and tickets "
       "for this account alone through an egress proxy that checks policy and "
       "attaches the key. Its call for the full renewal pipeline is blocked as "
       "outside the task, and sending the deck waits on the account executive, the "
       "only person policy lets release it. Across the foot, one record of every "
       "step, including the denied call.",
}


class BA(Fig):
    """figkit's Fig plus boxes, badges and connectors, all recorded so
    bin/check-figure can see them: a card the text escapes, an arrow that ends
    in mid-air or a line drawn through a label are errors, not taste."""

    def __init__(self, key, w, h, title, desc, narrow=False):
        super().__init__(w, h, title, desc)
        self.key = key
        self.parts[0] = self.parts[0].replace('aria-labelledby="ft fd"',
                                              f'aria-labelledby="{key}-t {key}-d"')
        self.parts[1] = self.parts[1].replace('id="ft"', f'id="{key}-t"')
        self.parts[2] = self.parts[2].replace('id="fd"', f'id="{key}-d"')
        self.shapes, self.links = [], []
        self.narrow = narrow
        for k, col in (("a", C["faint"]), ("g", GUARD)):
            self._def(f"m{k}", f'<marker id="{key}-{k}" viewBox="0 0 10 10" refX="9" refY="5" '
                               f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                               f'<path d="M0 0 L10 5 L0 10 z" fill="{col}"/></marker>')

    def set_height(self, h):
        h = int(math.ceil(h))
        self.parts[0] = self.parts[0].replace(f'0 0 {self.W} {self.H}"', f'0 0 {self.W} {h}"') \
                                     .replace(f'height="{self.H}"', f'height="{h}"')
        self.parts[3] = f'<rect width="{self.W}" height="{h}" fill="{C["plate"]}"/>'
        self.H = h

    # ── text in the page's voices ──
    @property
    def ts(self):
        return NARROW_TYPE if self.narrow else GLOSS

    @property
    def ns(self):
        # A badge's numeral is held to the same floor as every other run: at
        # 304 px a 12.25-unit numeral renders at 9.9 px, just under the 10 px
        # bin/check-figure allows.
        return NARROW_TYPE if self.narrow else NUM

    def name(self, x, y, s, tag):
        return self.text(x, y, s, NAME, C["ink"], "600", tag=tag, face="head")

    def gloss(self, x, y, s, tag, fill=None):
        return self.text(x, y, s, self.ts, fill or C["soft"], tag=tag)

    def lab(self, x, y, s, tag, fill=None):
        return self.text(x, y, s.upper(), self.ts, fill or C["soft"], "500", False, LS,
                         tag=tag, face="label")

    def width(self, s, kind):
        if kind == "name":
            return len(s) * self._adv(NAME, False, "600", "head")
        if kind == "label":
            return len(s) * (self._adv(self.ts, False, "500", "label") + LS * self.ts)
        return len(s) * self._adv(self.ts, False)

    # ── shapes ──
    STYLE = {
        "card":    ('fill="none"', RULE, 1, ""),
        "guard":   ('fill="none"', GUARD, 1.25, ""),
        "agent":   (f'fill="{WASH}"', RULE, 1, ""),
        # Containment is a boundary like the other three, so it carries the
        # accent; it is dashed because it is a room admitted traffic crosses,
        # not a checkpoint traffic stops at. The dash says "crossed here",
        # and nothing else in these figures is dashed.
        "guardzone": ('fill="none"', GUARD, 1.25, ' stroke-dasharray="5 4"'),
        "zone":    ('fill="none"', C["faint"], 1, ' stroke-dasharray="4 3"'),
        "blocked": ('fill="none"', RULE, 1, ' stroke-dasharray="3 3"'),
    }
    # A connector may cross only what is not solid: containment and the sandbox
    # are zones the traffic passes through, which is why they are drawn dashed.
    SOLID = {"card", "guard", "agent"}

    def box(self, x, y, w, h, kind, tag):
        fill, stroke, sw, dash = self.STYLE[kind]
        self.parts.append(f'<rect x="{x + .5:g}" y="{y + .5:g}" width="{w - 1:g}" '
                          f'height="{h - 1:g}" rx="4" {fill} '
                          f'stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        self.shapes.append({"tag": tag, "kind": kind, "x": x, "y": y, "w": w, "h": h,
                            "solid": kind in self.SOLID, "sw": sw})

    def badge(self, cx, cy, n, tag):
        self.parts.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{GUARD}"/>')
        self.text(cx - 3.3, cy + 3.9, str(n), self.ns, C["plate"], "600", True, tag=f"#{tag}")
        self.shapes.append({"tag": f"badge{tag}", "kind": "badge", "x": cx - 8, "y": cy - 8,
                            "w": 16, "h": 16, "solid": True})

    def node(self, x, y, w, h, name, gloss=(), kind="card", num=None, tag="", lh=14.5):
        self.box(x, y, w, h, kind, tag)
        if num:
            self.badge(x, y, num, tag)
        # A name may be given as several lines: a narrow composition sets the
        # same card at half the width, and the paper's own term for a thing is
        # not shortened to fit a phone.
        names = name if isinstance(name, (list, tuple)) else [name]
        for i, n in enumerate(names):
            self.name(x + PAD, y + 21 + i * 15, n, f"{tag}.n{i}")
        gy = y + 37 + (len(names) - 1) * 15
        for i, g in enumerate(gloss):
            # A description is a sentence, so its first word is capitalised
            # here rather than in every string: the later lines are that same
            # sentence wrapped, and capitalising those would start a sentence
            # mid-clause.
            self.gloss(x + PAD, gy + i * lh, sentence(g) if i == 0 else g,
                       f"{tag}.g{i}")
        return (x, y, w, h)

    # ── connectors ──
    def link(self, pts, kind="flow", head=True, tag="", bar=False, free=False,
             both=False):
        """An orthogonal connector. flow: a request or traffic (faint, solid).
        grant: an authorization decision (accent, dashed). record: what an
        enforcement point writes down (accent, solid) — it carries the accent
        because the record is kept outside the agent, and it is solid because
        it is traffic and not a decision. bar: ends in a stop instead of a head
        — the call was blocked. both: a head at each end, for a connector that
        is a question and its answer rather than a one-way flow."""
        col, sw, dash, m = {"flow": (C["faint"], 1.1, "", "a"),
                            "grant": (GUARD, 1.25, ' stroke-dasharray="5 3"', "g"),
                            "record": (GUARD, 1.25, "", "g")}[kind]
        # The caller gives the card it addresses, and self.links keeps that, so
        # bin/check-figure still sees where the call was aimed. What is drawn
        # stops STOP_GAP short of it: the point of the figure is that the call
        # never arrived.
        drawn = list(pts)
        if bar:
            (x1, y1), (x2, y2) = drawn[-2], drawn[-1]
            if y1 == y2:
                drawn[-1] = (x2 - math.copysign(STOP_GAP, x2 - x1), y2)
            else:
                drawn[-1] = (x2, y2 - math.copysign(STOP_GAP, y2 - y1))
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in drawn)
        mk = f' marker-end="url(#{self.key}-{m})"' if head and not bar else ""
        # The markers are declared orient="auto-start-reverse", so one marker
        # serves both ends: at the start it turns to point back down the line.
        if both and head and not bar:
            mk = f' marker-start="url(#{self.key}-{m})"' + mk
        self.parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"'
                          f'{dash}{mk}/>')
        if bar:
            (x1, y1), (bx, by) = drawn[-2], drawn[-1]
            if y1 == by:
                self.parts.append(f'<path d="M{bx:g} {by - STOP_HALF:g} '
                                  f'L{bx:g} {by + STOP_HALF:g}" '
                                  f'stroke="{GUARD}" stroke-width="{STOP_W}"/>')
            else:
                self.parts.append(f'<path d="M{bx - STOP_HALF:g} {by:g} '
                                  f'L{bx + STOP_HALF:g} {by:g}" '
                                  f'stroke="{GUARD}" stroke-width="{STOP_W}"/>')
        self.links.append({"tag": tag, "kind": kind, "pts": pts, "head": head and not bar,
                           "group": None, "free": free})

    def write(self, name):
        """Set the drawing on its canvas: MARGIN of air on every side, the
        content translated into it, and every manifest coordinate moved with it
        so the checker sees the canvas the reader does."""
        m = MARGIN
        cw, ch = self.W + 2 * m, int(math.ceil(self.H)) + 2 * m
        self.parts[0] = re.sub(r'viewBox="0 0 [\d.]+ [\d.]+" width="[\d.]+" height="[\d.]+"',
                               f'viewBox="0 0 {cw} {ch}" width="{cw}" height="{ch}"',
                               self.parts[0])
        self.parts[3] = f'<rect width="{cw}" height="{ch}" fill="{C["plate"]}"/>'
        self.parts.insert(4, f'<g transform="translate({m} {m})">')
        self.parts.append("</g>")
        for b in self.boxes:
            b["x"] += m
            b["y"] += m
        for sh in self.shapes:
            sh["x"] += m
            sh["y"] += m
        for l in self.links:
            l["pts"] = [(x + m, y + m) for x, y in l["pts"]]
        self.W, self.H = cw, ch
        meta = {"W": self.W, "H": self.H, "shapes": self.shapes, "links": self.links,
                "margin": m}
        super().write(name, out_dir=HERE)
        (HERE / f".{name}.geom.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")



# ── Figure 2: the four boundaries around one agent ───────────────────────────
# Containment is drawn as the room the agent runs in, and it holds two places,
# not one: the container sandbox the agent executes in, and the egress proxy
# every call leaves through. Both are dashed, because traffic crosses them.
# Splitting containment this way is what the drawing is for — the agent's own
# box has no exit, so the three checks the proxy makes (route, supply chain,
# identity) are the only way out, and each check is the point where one of the
# other boundaries is consulted. That is the claim the caption makes: every
# boundary sits outside the agent.
#
# Only the four boundaries carry numerals. The paper's Memory section is
# explicit that memory cuts across all four rather than forming a fifth, so
# drawing it here would put a fifth thing in a figure whose whole claim is that
# there are four. The sandbox and the proxy are places inside containment, not
# boundaries of their own, so they carry no numeral and no accent.
#
# Nothing starts at y=0: a badge is drawn on its card's top-left corner and
# reaches 8 units above it, and bin/check-figure keeps every mark 6 units clear
# of the canvas edge.
ROW_H = 52            # a card carrying one name and one line of gloss
ZONE_HEAD = 50        # a zone's own name and gloss, before its first card

# The widths are set by the longest gloss each box has to hold, not by taste:
# at the 736-unit canvas a gloss prints at 7.08 pt in the PDF, a hair over
# bin/check-figure's 7 pt floor, so the type cannot shrink to fit a narrower
# column. "Consults agentic supply chain" is the longest run in the drawing and
# it is what sets the egress proxy, and through it the whole left-hand block.
CONT_X, CONT_Y, CONT_W, CONT_H = 10, 100, 500, 290
SBOX_X, ZONE_Y, SBOX_W, ZONE_H = 22, 138, 218, 238
PROXY_X, PROXY_W = 256, 242
CARD_X, CARD_W = 268, 218      # the proxy's three checks
BUS_X, BUS_W = 538, 170
MIDLINE = 276                  # the agent's row: out of the sandbox, through
                               # the proxy, on to the business systems


def figure_2():
    f = BA("ba2", W, 562, CAPTION[2], ALT[2])

    f.node(10, 10, 200, 62, "Inbound requests",
           ("prompts, events, webhooks", "Content may be untrusted"),
           "card", tag="inbound")
    f.node(286, 10, 190, ROW_H, "Identity and access",
           ("IAM, scoped credentials",), "guard",
           num=BN["Identity and access"], tag="identity")

    f.box(CONT_X, CONT_Y, CONT_W, CONT_H, "guardzone", "containment")
    f.badge(CONT_X, CONT_Y, BN["Containment"], "containment")
    f.name(CONT_X + 12, CONT_Y + 21, "Containment", "containment.n")

    f.box(SBOX_X, ZONE_Y, SBOX_W, ZONE_H, "zone", "sandbox")
    f.name(SBOX_X + 12, ZONE_Y + 21, "Container sandbox", "sandbox.n")
    f.gloss(SBOX_X + 12, ZONE_Y + 37, "No secrets, no direct egress", "sandbox.g")
    f.node(34, 250, 194, ROW_H, "Agent", ("untrusted, no secrets",),
           "agent", tag="agent")

    f.box(PROXY_X, ZONE_Y, PROXY_W, ZONE_H, "zone", "proxy")
    f.name(PROXY_X + 12, ZONE_Y + 21, "Egress proxy", "proxy.n")
    f.gloss(PROXY_X + 12, ZONE_Y + 37, "Outside the container", "proxy.g")
    f.node(CARD_X, 188, CARD_W, ROW_H, "Network",
           ("approved egress only",), "card", tag="route")
    f.node(CARD_X, 250, CARD_W, ROW_H, "Supply chain check",
           ("consults agentic supply chain",), "card", tag="scheck")
    f.node(CARD_X, 312, CARD_W, ROW_H, "Identity check",
           ("IAM lookup, credential swap",), "card", tag="icheck")

    f.node(BUS_X, 250, BUS_W, ROW_H, "Business systems",
           ("CRM, finance, email",), "card", tag="business")
    f.node(10, 420, 220, ROW_H, "Agentic supply chain",
           ("approved sources, build time",), "guard",
           num=BN["Agentic supply chain"], tag="supply")

    # What comes in is traffic, so it is faint and solid. What the proxy asks
    # of a boundary is a decision, so it is accented and dashed, and it carries
    # a head at each end: the check asks, the boundary answers.
    f.link([(150, 72), (150, ZONE_Y)], "flow", tag="inbound-sandbox")
    # Source first, so the head lands on the sandbox: the supply chain admits
    # what the container loads at build time, not the other way round. Written
    # the other way round this draws the sandbox reporting into the supply
    # chain, which is a different claim and a wrong one.
    f.link([(110, 420), (110, ZONE_Y + ZONE_H)], "flow", tag="supply-sandbox")
    f.link([(230, 446), (380, 446), (380, ZONE_Y + ZONE_H)], "grant",
           tag="scheck-supply", both=True)
    f.link([(380, 62), (380, ZONE_Y)], "grant", tag="icheck-identity", both=True)
    f.link([(228, MIDLINE), (PROXY_X, MIDLINE)], "grant", tag="agent-proxy")
    f.link([(PROXY_X + PROXY_W, MIDLINE), (BUS_X, MIDLINE)], "grant",
           tag="proxy-business")

    # The record leaves containment solid and accented: it is traffic, not a
    # decision, and it is kept where the agent cannot reach it.
    # Leaving under the proxy, which is what writes it, and clear of the
    # supply-chain connector's lane. Containment ends at x=510, so a line
    # further right would start in mid-air rather than on its edge.
    f.link([(440, CONT_Y + CONT_H), (440, 500)], "record", tag="telemetry")
    f.gloss(452, 440, "Telemetry", "telemetry.l")

    f.node(10, 500, 698, ROW_H, "Observability",
           ("one record per run, outside the agent's reach",), "guard",
           num=BN["Observability"], tag="observability")

    f.set_height(562)
    f.write("figure-2")
    return f


# ── Figure 2, narrow: the same figure for a phone ────────────────────────────
# The wide composition's two columns become one: the sandbox sits above the
# proxy inside containment, which is the order the call travels anyway. What
# the phone gives up is where the other three boundaries attach. On the wide
# drawing each one meets the proxy check that consults it; here they land on
# containment's own edge, because an arrow long enough to reach past the room's
# label and its first zone reads as a detour rather than a connection. The
# telemetry arrow goes with them: observability sits below the business
# systems, so a line from containment to it would have to cross the cards in
# between. The record's claim is in the bar's own words and in the alt text.
def figure_2_narrow():
    f = BA("ba2n", NW, 800, CAPTION[2], ALT[2], narrow=True)

    f.node(10, 10, 340, 62, "Inbound requests",
           ("prompts, events, webhooks", "Content may be untrusted"),
           "card", tag="inbound")

    f.box(10, 100, 340, 420, "guardzone", "containment")
    f.badge(10, 100, BN["Containment"], "containment")
    f.name(22, 121, "Containment", "containment.n")

    f.box(22, 138, 316, 114, "zone", "sandbox")
    f.name(34, 159, "Container sandbox", "sandbox.n")
    f.gloss(34, 175, "No secrets, no direct egress", "sandbox.g")
    f.node(34, 188, 292, ROW_H, "Agent", ("untrusted, no secrets",),
           "agent", tag="agent")

    f.box(22, 268, 316, 238, "zone", "proxy")
    f.name(34, 289, "Egress proxy", "proxy.n")
    f.gloss(34, 305, "Outside the container", "proxy.g")
    f.node(34, 318, 292, ROW_H, "Network", ("approved egress only",),
           "card", tag="route")
    f.node(34, 380, 292, ROW_H, "Supply chain check",
           ("consults agentic supply chain",), "card", tag="scheck")
    f.node(34, 442, 292, ROW_H, "Identity check",
           ("IAM lookup, credential swap",), "card", tag="icheck")

    f.node(10, 548, 164, 66, "Identity and access",
           ("scoped credentials",), "guard",
           num=BN["Identity and access"], tag="identity")
    f.node(204, 548, 154, 66, ["Agentic supply", "chain"],
           ("approved sources",), "guard",
           num=BN["Agentic supply chain"], tag="supply")
    f.node(10, 642, 340, ROW_H, "Business systems",
           ("CRM, finance, email",), "card", tag="business")

    f.link([(180, 72), (180, 100)], "flow", tag="inbound-containment")
    f.link([(180, 240), (180, 268)], "grant", tag="agent-proxy")
    f.link([(185, 506), (185, 642)], "grant", tag="proxy-business")
    f.link([(92, 548), (92, 520)], "grant", tag="identity-containment", both=True)
    f.link([(281, 548), (281, 520)], "flow", tag="supply-containment")

    f.node(10, 722, 340, 66, "Observability",
           ("one record per run, outside", "the agent's reach"),
           "guard", num=BN["Observability"], tag="observability")

    f.set_height(800)
    f.write("figure-2-narrow")
    return f


# ── Figure 3: the deck run ───────────────────────────────────────────────────
# The run reads along the top — the untrusted invite, the agent in its sandbox,
# the person who approves — and everything the agent reaches for leaves through
# something outside it. The accent falls on exactly those things, so the drawing
# carries the section's six steps without numbering them: the registry (4), the
# proxy (2), the approval (5), the record (6), and the call for the renewal
# pipeline (3) stopped at the proxy's far side, where a bar replaces the head.
def figure_3():
    f = BA("ba3", W, 560, CAPTION[3], ALT[3])

    f.box(240, 10, 240, 166, "guardzone", "sandbox")
    f.name(250, 31, "Sandbox", "sandbox.n")
    f.gloss(250, 47, "No credentials inside", "sandbox.g")
    f.node(256, 76, 208, 72, "Sales agent",
           ("acts for the account", "executive"), "agent", tag="agent")

    f.node(10, 76, 180, 72, "Calendar invite",
           ("from outside the", "company; untrusted"), "card", tag="invite")
    # Policy names the one person who may release the deck, so the box says so:
    # without it the drawing shows an approval and not whose approval counts,
    # which is the identity and access the step turns on. Centred on the agent
    # row, so the connector still runs level.
    f.node(530, 69, 180, 86, "Account executive",
           ("approves in Slack;", "policy lets no one",
            "else release the deck"), "guard", tag="approver")

    f.node(10, 240, 180, 72, "Skill registry",
           ("reviewed, pinned", "skills only"), "guard", tag="registry")
    f.node(240, 240, 240, 56, "Egress proxy",
           ("checks policy, adds the key",), "guard", tag="proxy")
    f.node(530, 240, 180, 78, ["Full renewal", "pipeline"],
           ("outside this task:", "denied, and recorded"), "blocked", tag="pipeline")

    f.node(240, 360, 240, 56, "CRM and tickets",
           ("this account only",), "card", tag="business")

    f.link([(190, 112), (240, 112)], "flow", tag="invite-sandbox")
    f.link([(464, 112), (530, 112)], "grant", tag="agent-approver")
    f.link([(240, 166), (105, 166), (105, 240)], "flow", tag="sandbox-registry")
    f.link([(360, 176), (360, 240)], "grant", tag="sandbox-proxy")
    f.link([(480, 268), (530, 268)], "grant", bar=True, tag="proxy-pipeline")
    f.link([(360, 296), (360, 360)], "grant", tag="proxy-business")

    f.lab(110, 182, "loads skills", "loads")

    f.node(10, 450, 700, 56, "Observability",
           ("one record of every step, including the denied call",), "guard",
           tag="observability")

    f.set_height(516)
    f.write("figure-3")
    return f


# ── Figure 3, narrow: the same run for a phone ───────────────────────────────
# The wide drawing's three columns become one chain with two pairs in it. What
# the agent reaches for still leaves through the proxy, so the proxy keeps the
# full width and the connector to it threads the gap between the registry and
# the approver rather than running around them.
def figure_3_narrow():
    f = BA("ba3n", NW, 790, CAPTION[3], ALT[3], narrow=True)

    f.node(10, 10, 340, 52, "Calendar invite",
           ("from outside the company; untrusted",), "card", tag="invite")

    f.box(10, 92, 340, 150, "guardzone", "sandbox")
    f.name(20, 113, "Sandbox", "sandbox.n")
    f.gloss(20, 129, "No credentials inside", "sandbox.g")
    f.node(26, 150, 308, 76, "Sales agent",
           ("acts for the account", "executive"), "agent", tag="agent")

    f.node(10, 288, 160, 76, "Skill registry",
           ("reviewed, pinned", "skills only"), "guard", tag="registry")
    f.node(190, 288, 160, 90, ["Account", "executive"],
           ("approves in Slack,", "and no one else"), "guard", tag="approver")

    f.node(10, 410, 340, 52, "Egress proxy",
           ("checks policy, adds the key",), "guard", tag="proxy")

    f.node(10, 508, 160, 76, ["CRM and", "tickets"],
           ("this account only",), "card", tag="business")
    f.node(190, 508, 160, 76, ["Full renewal", "pipeline"],
           ("denied, recorded",), "blocked", tag="pipeline")

    f.link([(180, 62), (180, 92)], "flow", tag="invite-sandbox")
    f.link([(92, 242), (92, 288)], "flow", tag="sandbox-registry")
    f.link([(268, 242), (268, 288)], "grant", tag="agent-approver")
    f.link([(180, 242), (180, 410)], "grant", tag="sandbox-proxy")
    f.link([(90, 462), (90, 508)], "grant", tag="proxy-business")
    f.link([(270, 462), (270, 508)], "grant", bar=True, tag="proxy-pipeline")

    f.node(10, 630, 340, 66, "Observability",
           ("one record of every step,", "including the denied call"),
           "guard", tag="observability")

    f.set_height(706)
    f.write("figure-3-narrow")
    return f


# ── Figure 1: delegation across agents ───────────────────────────────────────
# A row of hops, and beneath it the thing that makes the row safe: the rep's
# context, issued outside every agent, naming the rep and the chain. Everything
# below the row hangs from the band and not from the billing agent — the agent
# may discount freely, and that is exactly why the cap cannot live inside it.
# The two outcomes sit squared under the band so each connector drops straight
# from the rule that decided it; nothing in the drawing points back up except
# the two short ticks that put the context inside both agents. The Fifth Draft
# drew a different example (a Slack agent denied at a payments service); the
# shape is its, the content the paper's.
def figure_1():
    f = BA("ba1", W, 506, CAPTION[1], ALT[1])

    f.node(10, 86, 200, 72, "Sales rep",
           ("may discount up to", "10% without approval"), "card", tag="rep")
    f.node(260, 86, 200, 72, "AI assistant",
           ("acts for the rep", "passes the ask on"), "agent", tag="assistant")
    f.node(510, 86, 200, 72, "Billing agent",
           ("acts for the rep", "may discount freely"), "agent", tag="billing")

    f.link([(210, 122), (260, 122)], "flow", tag="rep-assistant")
    f.link([(460, 122), (510, 122)], "flow", tag="assistant-billing")
    f.lab(174, 72, "asks for 25% off", "ask.l")
    f.lab(416, 72, "passes the request", "pass.l")

    f.node(10, 200, 700, 72, "The rep’s context travels with the request",
           ("Access is issued outside every agent and names the rep and the whole chain,",
            "so the rep’s limit binds wherever the request lands"), "guard", tag="context")
    f.link([(360, 200), (360, 158)], "grant", tag="context-assistant")
    f.link([(610, 200), (610, 158)], "grant", tag="context-billing")

    f.node(70, 320, 260, 72, "25% discount",
           ("refused: above the", "rep’s 10% limit"), "blocked", tag="refused")
    f.node(390, 320, 260, 72, "10% discount",
           ("applied to the order",), "card", tag="applied")
    f.link([(200, 272), (200, 320)], "grant", bar=True, tag="context-refused")
    f.link([(520, 272), (520, 320)], "grant", tag="context-applied")

    f.node(10, 440, 700, 56, "Record",
           ("the rep, both agents, the 25% asked, the 10% applied, "
            "and the rule that capped it",), "guard", tag="record")

    f.set_height(506)
    f.write("figure-1")
    return f


# ── Figure 1, narrow: the same hops for a phone ──────────────────────────────
# The row becomes a column, and the context band keeps its place beneath the
# hops it covers: one arrow reaches the agent above it, the other runs up the
# right lane to the assistant, because context that only reached the last agent
# would say the opposite of what the band says.
def figure_1_narrow():
    f = BA("ba1n", NW, 602, CAPTION[1], ALT[1], narrow=True)

    f.node(10, 10, 340, 52, "Sales rep",
           ("may discount up to 10%",), "card", tag="rep")
    f.node(10, 92, 300, 66, "AI assistant",
           ("acts for the rep", "passes the 25% ask on"), "agent", tag="assistant")
    f.node(10, 188, 300, 66, "Billing agent",
           ("acts for the rep", "may discount freely"), "agent", tag="billing")
    f.link([(180, 62), (180, 92)], "flow", tag="rep-assistant")
    f.link([(180, 158), (180, 188)], "flow", tag="assistant-billing")

    f.node(10, 284, 340, 86, ["The rep’s context travels", "with the request"],
           ("Access is issued outside every", "agent and names the chain"),
           "guard", tag="context")
    f.link([(180, 284), (180, 254)], "grant", tag="context-billing")
    f.link([(330, 284), (330, 125), (310, 125)], "grant", tag="context-assistant")

    f.node(10, 400, 164, 76, "25% discount",
           ("refused: above", "the 10% limit"), "blocked", tag="refused")
    f.node(186, 400, 164, 76, "10% discount",
           ("applied to", "the order"), "card", tag="applied")
    f.link([(92, 370), (92, 400)], "grant", bar=True, tag="context-refused")
    f.link([(268, 370), (268, 400)], "grant", tag="context-applied")

    f.node(10, 506, 340, 86, "Record",
           ("the rep, both agents, the 25%", "asked, the 10% applied, and",
            "the rule that capped it"), "guard", tag="record")

    f.set_height(602)
    f.write("figure-1-narrow")
    return f


if __name__ == "__main__":
    figure_1()
    figure_1_narrow()
    figure_2()
    figure_2_narrow()
    figure_3()
    figure_3_narrow()
