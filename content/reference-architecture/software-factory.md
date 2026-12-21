---
title: The Secure Software Factory
layout: reference-architecture
refarch: softwareFactory

# Every sentence this page writes in its own voice, beside the page it
# belongs to. The layout is shared by every reference architecture, so none of
# this lives in the template: a paper that leaves a field out loses that
# passage rather than borrowing another paper's words.
kicker: Agent Baseline, applied to the software factory
subtitle: The Secure Software Factory
subject: The software factory

opening: >-
  A software factory uses AI agents to turn a prompt, ticket or specification
  into tested code, and increasingly to deploy and operate it. This
  architecture keeps what an agent decides apart from what it may do: the agent
  proposes, policy authorizes, and infrastructure enforces.

boundariesHeading: Four boundaries
boundariesLead: >-
  An agent needs room to reason and try things. Four boundaries enforce what it
  can actually do, from outside its own decisions, whether it cooperates or
  not.

# The paper's "A factory in action", cut to the moment that shows the
# separation, then the line that keeps tested code and the boundaries from
# reading as one thing (paper: the loops decide whether the software is
# acceptable, the boundaries what agents may do).
afterFigure: >-
  Take an incident agent allowed to read one service's logs for the last hour.
  If it decides it needs another service's logs, the proxy blocks the request
  until a new authorization decision grants them. Tests are a separate check:
  code can pass every one and still come from an agent that reached too far.

levelsHeading: Three levels of autonomy
levelsLead: >-
  The three levels differ in who chooses the next step: a developer, a
  predefined workflow, or an agent. The four boundaries stay the same. What
  grows is the share of supervision the infrastructure takes over from people.

paperLead: >-
  The paper starts from real failures, like an agent that deleted a production
  database in nine seconds, and names the control each one lacked. It then
  shows what to build at each level, mapped to Agent Baseline's controls.
---
