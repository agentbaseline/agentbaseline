---
title: Secure Business Agents
layout: reference-architecture
refarch: secureBusinessAgents

# Every string below is the launch copy, word for word, from the working
# doc "Agent Baseline site copy: Secure Business Agents". Change the doc
# first, then this file.
kicker: Agent Baseline, applied to business agents
subtitle: Secure Business Agents
subject: Business agents

opening: >-
  A business agent is an agent a business runs to do work in its systems of
  record, such as a CRM, ERP, HRIS, and email, for the people, teams, and
  functions that use it. It reads untrusted content, holds private data, and
  can send information out, so it can't be trusted to enforce its own limits.
  This architecture puts those limits in infrastructure the agent can't change.

boundariesHeading: Four boundaries
boundariesLead: >-
  Every business agent needs four security boundaries. Each is enforced
  outside the agent, holds whatever the agent intends, and applies the same
  way to agents a business builds and agents it buys.

# The paper's delegation example, cut to the moment that shows why identity
# has to travel with the request.
afterFigure: >-
  Identity has to travel with every handoff between agents. Say a rep may
  discount up to 10% and asks an assistant for 25% off. If the billing agent
  only knows that the assistant asked, it applies 25%, and nothing records
  which rep wanted it. If the rep's identity travels with the request, the
  rep's limit applies instead, and the record names both agents and the rule.

levelsHeading: Four maturity levels
levelsLead: >-
  At each level, two things change: who the agent serves and who starts its
  work. First come employees' own tools, then agents the company approved,
  then agents a team shares, and finally agents that start work on their own
  and hand it to each other. Every level needs all four boundaries, and each
  level adds a security challenge of its own.

paperLead: >-
  The paper defines business agents and the kinds of work they do, explains
  each boundary and maturity level in detail, and maps the boundaries to Agent
  Baseline's six outcomes. It walks one sales agent through a single run, step
  by step, including the call that policy blocked.
---
