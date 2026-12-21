# The paper's figures — what each one shows, and where the composition came from

The paper this repository publishes is the Sixth draft, and it was written
without drawings: it carried three figures as bracketed notes. Two said "Use the
diagram from the Fifth Draft", and the third said a new drawing was needed. The
Fifth Draft is a separate document — this paper's own revision history never
held an image — and its three diagrams were read out of it, so the compositions
below are the working group's, not invented here. The notes are gone from the
paper now; each is a figure reference whose caption and alt text come from
`build-figures.py`, and `bin/check-copy` holds the two to each other.

Every figure here is generated: CI deletes each SVG, runs the generator, and
fails on any difference or any file the generator did not write. The Fifth
Draft's drawings are JSX modules in Keycard's brand (dark plate, the Keycard
mark, Iris for agents, Geist and PP Supply Sans), which is not the system the
published papers share — `whitepaper/figures/figkit.py`: a white plate, one
accent, structure from position and hairlines, and geometry `bin/check-figure`
can prove. The composition carries over; the brand does not.

Each figure has a wide composition and a narrow one. The narrow is a different
arrangement of the same relationships, not the wide drawing scaled down, because
scaling makes every label illegible — `bin/check-figure` rule 9 enforces this.

## What the accent means, in all three

Olive marks what is enforced outside the agent. Dashed olive marks a boundary
the run crosses rather than stops at — containment, and the sandbox that is
containment in Figure 3. A bar instead of an arrowhead marks a call policy
refused. None of this is spelled out under the drawings: a figure that needs a
key to be read has not been drawn yet, so the cards say what they are and the
paper's text around them says the rest. Figure 2 alone numbers its four cards, and those numbers are the
paper's: each boundary's place among the sections of "The four security
boundaries", read out of the paper when the figures are built, so reordering
the paper renumbers the drawing. No other figure numbers anything, so a numeral
in these drawings always means a boundary.

## Figure 1 — delegation across agents

Section: "Delegation across agents". **New composition**, and the paper says
why: the Fifth Draft's figure shows a different example.

- The Fifth Draft drew: ENGINEER (now on growth team) → SLACK AGENT (acts for
  engineer) → SOFTWARE FACTORY (acts for engineer) → PAYMENTS SERVICE (change
  denied), the last arrow in the warning colour, with "policy checks current
  team" beside it.
- The paper wants the discount example: the rep may discount up to 10%, asks an
  assistant for 25% off, the assistant passes it to a billing agent that may
  discount freely, and the rep's limit binds anyway.
- What carried over is the shape, which is the point of the figure: a row of
  hops, each agent naming who it acts for; a band beneath the row for the rep's
  context, which names the rep and the whole chain; a refusal, marked; and a
  record at the foot naming the person, both agents, and the rule.
- One departure from the Fifth Draft's shape: the two outcomes hang from the
  band, not from the billing agent. The paper's billing agent may discount
  freely, so the cap cannot be drawn as something the agent applies to itself.
  They sit squared under the band, one connector each, straight down.

## Figure 2 — the four security boundaries around one agent

Section: "The four security boundaries". Carries over with one departure.

- CONTAINMENT is the room the agent runs in, and the AGENT (untrusted, holds no
  secrets) sits inside it. The other three boundaries sit outside.
- Left, outside: UNTRUSTED CONTENT (email, tickets, docs) and AGENTIC SUPPLY
  CHAIN (approved sources only) reach the agent.
- Right, outside: IDENTITY AND ACCESS (checks policy on every request, attaches
  a scoped credential) takes the agent's request and passes it to BUSINESS
  SYSTEMS (CRM, finance, email). Those two connectors carry the accent: this is
  the path authority travels.
- Across the foot, full width: OBSERVABILITY, one record per run, outside the
  agent's reach.
- The departure: the Fifth Draft drew MEMORY outside containment, unnumbered.
  It is gone. The paper's Memory section says memory cuts across all four
  boundaries rather than forming a fifth, so a fifth card in the figure whose
  whole claim is that there are four argued against the paper.

## Figure 3 — the deck run

Section: "Example: a sales agent at Level 2". Carries over whole, and says the
section's six steps without numbering them.

- Top row: CALENDAR INVITE (untrusted input) triggers the SALES AGENT (acts for
  the account executive) inside a dashed SANDBOX holding no credentials; the
  agent asks the ACCOUNT EXECUTIVE, who approves in Slack and is the only
  person policy lets release the deck. That last clause is step 5's identity
  and access, which the box used to leave to the prose: an approval nobody is
  named for is just a human in the loop. The Fifth Draft labelled that box
  ACCOUNT OWNER; the paper says account executive throughout, and the paper's
  word wins.
- Middle row: SKILL REGISTRY (reviewed, pinned skills only), reached by a "loads
  skills" connector from the sandbox; EGRESS PROXY (checks policy, adds the key)
  directly beneath the agent; and FULL RENEWAL PIPELINE (outside this task),
  reached through the proxy and stopped there by a bar.
- Bottom: CRM AND TICKETS (this account only), reached through the proxy.
- Across the foot: OBSERVABILITY, one record of every step, including the denied
  call.
