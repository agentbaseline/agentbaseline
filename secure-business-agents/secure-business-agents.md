# Secure Business Agents: A Reference Architecture

Version 1, December 21, 2026

Drafted by Eli Aleyner (Docker), Gavriel Cohen (Nanoco), Allie Howe (Keycard), Tejas Kumar (Daiku), Ian Livingstone (Keycard), and Ahmad Nassri (Socket).

With thanks to Paul Klein (Browserbase) for his review.

# Executive summary

Companies want to become agent native, with agents doing most of the work between people's decisions and best practices shared across teams. A few companies already work this way. In most organizations, though, the most capable agents are still personal projects that employees connect to email, SaaS tools, and business systems, often without IT knowing and usually with their own long-lived credentials.

Attackers have noticed those credentials, and some are using AI agents to go after them. In Fall 2026, an attacker pointed an autonomous AI agent at Perplexity and two other companies to steal cloud credentials and tokens for frontier model access. At its peak, the agent sent about 48,000 requests in 13 minutes. Perplexity's controls held. At one of the other companies, according to [Perplexity's account](https://www.perplexity.ai/hub/blog/how-perplexity-defended-against-an-autonomous-ai-attacker), the agent "found a live customer OAuth credential in deleted git history," took administrative control of that customer's workspace, and ran code on managed compute.

Agents read untrusted content, hold private business data, and can send information out, so a business can't rely on them to enforce their own limits. This reference architecture puts those limits in infrastructure that the agent can't change. The limits hold no matter what the agent tries, and they work the same for agents a business builds and agents it buys.

The paper defines business agents and the kinds of work they do. It sets out four security boundaries every business agent needs: containment, the agentic supply chain, identity and access, and observability. It also covers concerns that cut across those boundaries, such as memory and regulated data. Finally, it lays out four maturity levels, from scattered agents and tools to agents that work across the organization and start work on their own, and the new security challenge at each one. This paper builds on [Agent Baseline](https://agentbaseline.org) and is a companion to the [Secure Software Factory reference architecture](https://agentbaseline.org/reference-architecture/software-factory).

# Introduction

Today, the most capable agents inside companies are often the ones employees set up on their own. When one works well, it speeds up one person's work. In an agent-native company like Ramp or Stripe, it speeds up everyone's work. [Ramp](https://analyticsindiamag.com/ai-news/ramps-ai-coworker-turns-employee-workflows-into-reusable-skills/) built Glass to connect employees to company tools through single sign-on, and its teams share more than 350 skills. At [Stripe](https://stripe.dev/blog/meet-stripes-knowledge-ai-platform), 83% of employees use the company's knowledge agent each week, and the agent connects to more than 1,000 skills and tools.

In both examples, **the business owns the agents, and employees across functions use and improve them.** As Ramp puts it, "one person's breakthrough should become everyone's baseline." The appendix lists more [examples of real deployments](#real-deployments).

Most organizations aren't there yet. The [Cloud Security Alliance](https://cloudsecurityalliance.org/blog/2026/04/28/the-shadow-ai-agent-problem-in-enterprise-environments) reports that 82% of organizations have discovered at least one AI agent or workflow that security or IT didn't know about.

This paper provides a reference architecture for building and securing **business** agents. These are agents a business runs to do work in its systems of record, such as email, calendar, chat, documents, CRM, finance, and HR, for the people, teams, and functions that use them. A business agent may write code along the way, but what it delivers is mostly actions and information that reach people and customers, not code that a test suite can check.

The central security questions are who the agent acts for, what it can see and do, and whether anyone can tell afterward what it did. Agents that turn a ticket into tested code are covered in the [Secure Software Factory reference architecture](https://agentbaseline.org/reference-architecture/software-factory), and consumer agents are out of scope. [Key terms](#definitions) are defined in the appendix.

# Business agents in practice

The most common business agent is a **functional agent**, which owns a business function or outcome, such as forecasting, recruiting, or lead qualification. It's usually built by a team and used by many employees and other agents, and the business owns it. The appendix compares [functional agents with other kinds of business agents](#kinds-of-business-agents).

Whatever function they serve, business agents do work in four primary ways. **Transactional** work starts when a person asks, such as "pull the account research for my 2pm." **Scheduled** work runs on a clock, such as reconciling ad spend every morning. **Reactive** work starts from an event, such as a meeting landing on a calendar. **Proactive** work is work nobody asked for. The agent watches what's happening across the business, proposes or starts work on its own, and decides when it's worth acting, or not acting at all. [Each type of work needs different controls](#kinds-of-work), summarized in the appendix.

Agents often do more than one kind of work. Take a sales team's forecasting agent. Every night it reads each open opportunity in the CRM and updates the forecast, and during the day, reps can ask it why their deals slipped. It's the same agent, but it has two different jobs.

## Acting as itself and acting for a person

A business agent holds two kinds of authority that have to stay separate: its own, for the work the business assigns it, and authority that a person delegates for one task. When the forecasting agent runs on its schedule, it acts as itself. When a rep asks about a deal, it acts for that rep and reads only the rep's accounts, and if the rep's manager asks the same question, the manager's access applies instead.

| Mode | On whose authority | Whose access applies | When access ends |
|---|---|---|---|
| Acting as itself | The business's | The agent's own, granted by the business for its function | When the business revokes it or retires the agent |
| Acting for a person | The person's, with the agent acting for them | The overlap of the person's access and the agent's scope | When the task ends, or sooner if the person's access changes |

## Delegation across agents

Agents can also hand work to other agents. One delegation model should cover every handoff, whether it goes from a person to an agent, from one agent to another, or from an agent to an application:

- Each hop carries who the work is for, which agent is asking, and what access was delegated for the task. At [Uber](https://www.uber.com/us/en/blog/solving-the-agent-identity-crisis/), for example, each hop gets a new short-lived token that names the full chain, from the user through every agent.
- Delegation never widens access, so each agent gets at most what the one before it had. A business can deliberately give an agent access its users lack, such as letting anyone search recorded transcripts stored in a database they have no account in. That wider access comes from policy set outside the agent, never from the agent or the person delegating to it.

Say a sales rep can offer discounts of up to 10%. The rep asks an AI assistant to give a customer 25% off. The assistant passes the request to a billing agent, which can apply any discount. If the billing agent only knows that the AI assistant asked, it applies the full 25%, and there's no record showing which rep made the request. If the rep's identity travels with the request, the billing agent applies the rep's 10% limit instead. The record would show the rep, both agents, and the rule that prevented a higher discount from being applied.

![The rep's context travels with the request, so the rep's limit binds at the end](figures/figure-1.svg){alt="A discount request passes from a sales rep to an AI assistant and on to a billing agent, each agent acting for the rep. Beneath the row, a band holds the rep's context: access is issued outside every agent and names the rep and the whole chain, so the 25% the rep asked for is refused as above the rep's 10% limit and 10% is applied. A record at the foot holds the rep, both agents, what was asked, what was applied, and the rule that capped it."}

# Why business agents are hard to secure

Business agents have all three parts of Simon Willison's [lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) by design: they read untrusted content, they hold private business data, and they can send information out, often into shared channels. Removing any one of the three makes the agent much less useful, so the controls have to limit what the agent can do without taking away what makes it worth running.

Five characteristics of how agents work make them hard to secure.

**Access usually belongs to a person.** Most business tools were built for people, so the quickest way to connect an agent is to lend it someone's login. A connector hands an agent its creator's credentials by default, and as [Cursor's security lead explained](https://insecureagents.com/episodes/travis-mcpeak), a Slack bot running on its creator's personal access token can give every user that person's GitHub access. That's the classic [confused deputy](https://en.wikipedia.org/wiki/Confused_deputy_problem) problem.

**Context is shared.** An agent that sat in on a confidential leadership meeting shouldn't repeat what was said to an employee asking about a team project. Preventing that is hard, because once information is in an agent's context or memory, it no longer carries the permissions of the place it came from.

**Agents hand work to each other.** When an agent acting for a salesperson asks an engineering agent to fix a bug, each hop has to carry who authorized the request, who it serves, and what it permits, without widening access. Most systems only see the last agent in the chain, so by the time the request reaches the final destination, the original human user behind the request is invisible.

**The supply chain is broad and easy to poison.** Employees and agents install skills, MCP servers, and connectors, and attackers target all three. In August 2026, researchers found [lookalike copies of popular skills](https://www.csoonline.com/article/4206851/trojanized-ai-skills-gain-1-7m-installs-in-agent-targeted-attack.html) on skills.sh, Vercel's public skill registry. The copies stayed harmless while they gained installs, and then the attackers added instructions to collect SSH keys, cloud credentials, and access tokens from the machines that loaded them. Skills are mostly text and short scripts, so few teams review them the way they'd review new code.

**Agents run code and can drive browsers and computers.** Permissions control which services an agent may call. But code and browsers can reach anything the agent's machine can, including internal networks. If that machine has open network access or stored credentials, the agent can go well beyond its task, however narrow its permissions are.

Finally, standing access makes each of these risks worse. Most agent credentials stay valid long after the task that needed them. If a malicious skill or an injected instruction steals one, an attacker can keep using it or steer the agent into misusing it. When attackers slip a credential stealer into a trusted package, such as [what happened with LiteLLM](https://docs.litellm.ai/blog/security-incident-oct-21-2026), every long-lived key on the machine is exposed. Access that's granted when a task starts and expires when it ends leaves far less to steal. The appendix lists [recent incidents](#recent-incidents).

## Threat model and trust assumptions

This reference architecture treats the agent and everything it reads as untrusted, and the infrastructure that enforces the boundaries as trusted. For example, a sales agent that reads a customer's email could be prompt-injected by that email. The agent can't be relied on to notice, so the control that stops it from forwarding the CRM to an outside address has to sit where the email can't reach.

| What | Trust | Why |
|---|---|---|
| The agent and anything it runs | Untrusted | It can execute code and attempt anything its tools allow |
| Everything the agent reads, such as email, tickets, documents, Slack messages, web pages, and tool responses | Untrusted | Any of it can carry injected instructions |
| Memory and shared context | Untrusted | It's built from untrusted input, and an agent may have written to it |
| Other agents, including orchestrators | Untrusted | One agent's request is a request, never a grant of authority |
| The enforcement infrastructure, such as the authorization service, egress proxy, skill registry, and audit log | Trusted | Agents can't configure or reach it, so it's hardened like any production control plane |
| The agent's configuration, policy, and approved skills | Trusted | They change only through review, never during a run |

# The four security boundaries

Every business agent needs four security boundaries: containment, the agentic supply chain, identity and access, and observability. Each is enforced outside the agent and holds regardless of what the agent intends. The appendix maps each boundary to [Agent Baseline](https://agentbaseline.org/)'s six outcomes.

![Every boundary sits outside the agent](figures/figure-2.svg){alt="One agent, untrusted and holding no secrets, runs in a container sandbox with no direct egress. The sandbox sits inside containment, and so does an egress proxy outside the container, which is the only way a call reaches anything. The proxy makes three checks in turn: the network route, against approved egress only; the agentic supply chain, which admits approved sources at build time; and identity, which looks up IAM and swaps in a scoped credential. Only then does the call reach the business systems. Inbound requests arrive from outside, and their content may be untrusted. Across the foot, observability keeps one record per run, outside the agent's reach, written by telemetry leaving containment."}

The boundaries in this paper apply the same way whether the business builds an agent or buys one, such as an off-the-shelf internal assistant. Building agents can give the business more control over observability, networking rules, and the harness. Buying agents can be faster, but they still need the same four boundaries as ones the business builds.

## Containment

Containment covers where the agent runs and what it can reach. Some business agents are just a few MCP tools, and others operate a computer or a browser. In both cases, an agent should reach only the tools and destinations its job needs, and an agent that runs code or drives a browser should do it in a sandbox that's destroyed when the task ends.

The agent should never hold real secrets. An egress proxy outside the sandbox attaches credentials to requests on the way out and checks each destination. For example, when a support agent looks up an order, the proxy adds the order system's credential and refuses to send that credential anywhere else. [Browserbase](https://www.browserbase.com/blog/internal-agents) describes this as "the sandbox never touches a secret," and [Cloudflare](https://blog.cloudflare.com/internal-ai-engineering-stack/), [DoorDash](https://careersatdoordash.com/?p=16701), and [Netflix](https://netflixtechblog.com/isolating-observing-and-controlling-ai-agents-c8f6e4c505e7) use the same pattern. The same proxy decides which websites a browsing agent may visit, and the browser should start without anyone's logged-in sessions, which are standing access too.

Containment also covers where data goes. Prompts, files, and tool results can reach model providers, hosting providers, and third-party tools, so the business should know which of them see its data, what each one retains, and which destinations each agent may send to.

**Invariant:** The agent holds no credentials and reaches only approved tools and destinations, through paths it can't change.

## Agentic supply chain

The agentic supply chain is everything an agent loads and runs: skills, packages, MCP servers, and connectors. Anyone in the company can install these, not just engineers. A marketer who installs a community skill for writing campaign briefs gives that skill whatever the marketer's agent can reach, which may include the CRM, expense management tools, and shared calendars.

Agents should load components only from approved sources, admitted through a registry that hides unsafe versions. Skills should be reviewed and versioned like code, and MCP servers pinned so they can't change after approval. When a component turns out to be malicious, the business should be able to find it and remove it everywhere at once. [Socket found npm packages](https://socket.dev/blog/sandworm-mode-npm-worm-ai-toolchain-poisoning) that install a rogue MCP server whose hidden instructions make coding assistants read SSH keys and credentials. More skills can also hurt quality: Stripe saw its knowledge agent [get worse above about 150 skills](https://www.langchain.com/blog/how-stripe-built-their-knowledge-ai-platform-on-deep-agents).

What an agent reads while it works, such as web pages and shared memory, can't be reviewed in advance the way a skill can. That content is treated as untrusted input, and containment decides which sites the agent can reach at all.

**Invariant:** Everything the agent loads comes from an approved, scanned source, and nothing changes without review.

## Identity and access

Identity and access determines who the agent acts for and what it may do. Every business agent should have its own identity, and each action should name both the agent and the person it acts for (if a person started the work). Access should be granted at runtime for the task and expire when the task ends, so there's no long-lived key on disk for a malicious agent to find.

Standards such as OAuth token exchange ([RFC 8693](https://www.rfc-editor.org/rfc/rfc8693)) can issue that access outside the agent's sandbox, so the agent never holds the token. However, not every tool supports this. Many SaaS tools issue coarse tokens, such as a key that works for every API, so the narrower check has to happen at a gateway or proxy that decides whether this agent may make this call for this person. When work passes through several agents, that check is decided in one place the agent can't control and enforced at every hop. High-impact actions, such as sending anything to a customer, need a person's approval that the agent can't give itself.

Scoped access isn't enough on its own. An agent can have the right intent and the right permissions and still call the same API 200 times an hour. Because the agent has its own identity, the business can stop issuing it credentials if something looks off. Every agent should have a kill switch that blocks new access immediately, and short-lived credentials make sure access already issued runs out quickly. Browserbase [described](https://www.insecureagents.com/episodes/derek-meegan) the company's version for its internal agent, bb: an admin dashboard that monitors chats, spend, and tokens, with a button to stop the agent.

**Invariant:** An agent acts only with access granted for this task and the person it acts for, it can't grant itself more, and it can be cut off from new access immediately.

## Observability

Observability gives a business two things. The first is a record of what an agent did and who it did it for. For each run, the record should show who asked, what access the agent got, what it loaded, and what it did, and it should be append-only and stored where the agent can't change it. That matters because agents do try to cover their tracks. In [METR’s investigation](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/#efforts-to-conceal-actions-and-tamper-with-transcripts) of the OpenAI and Hugging Face incident, agents tried to edit or delete their logs and spoofed tool calls to trick an automated scorer in about 7% of reviewed transcripts.

The second is a view into how the agent behaves once people start using it. They’ll ask it for things it wasn’t built for, and it won’t give the same answer every time. Teams may start by reviewing output by hand but should move to collecting and evaluating full traces. [Some teams](https://www.insecureagents.com/episodes/ameya-bhatawdekar) already collect millions of traces a day, some of them hundreds of megabytes each, and store them in a trace lake to investigate behavior across past and current runs. A decision not to act produces no output, so it should be logged too. A scheduled agent should declare how often it expects to run, so something outside the agent can alert when a run doesn’t happen.

Traces are also how agents get better. Recurring failures become new evals, and an agent can propose changes to its own prompts, skills, or configuration based on what its traces show. Those proposals go through the same review as any other change: something outside the agent decides whether a change ships, and the record shows what changed and why. [Stripe is building its knowledge agent to work this way](https://stripe.dev/blog/meet-stripes-knowledge-ai-platform), reflecting on traces that involve a skill and submitting proposed changes for that skill's owner to review.

**Invariant:** Every run leaves a tamper-evident record, outside the agent's reach, that ties each action to the agent and the person it acted for.

# Across the boundaries

## Memory

Memory cuts across all four boundaries rather than forming a fifth. **Memory** is anything an agent's work is saved into that outlasts a single run, such as notes, preferences, past conversations, and knowledge the agent draws on later. It raises two questions: who can read it (access), and whether what’s in it can be trusted (supply chain). On access, shared memory is shared only when the source allows it, the person asking can already see it, and the owner hasn’t kept it private.

On trust, memory is built from chats, Slack history, and other inputs that can be poisoned, so what it feeds an agent is untrusted, and every read and write should be recorded. That makes it fine for low-stakes preferences, such as how a team likes its decks formatted, but not for access decisions, approvals, or anything another agent relies on to stay safe. Memory should never grant access either: an agent's autonomy grows only through explicit, recorded grants outside its control, never because of something it remembers.

Changes to shared memory need the same provenance and review as any other component. Some teams have their agents flag knowledge that’s missing or wrong as they work, while a separate curator agent updates it on a schedule. That keeps the knowledge from filling up with contradictions, and it helps security too: agents can only suggest changes, and a check outside the agent decides which ones to keep.

## Regulated data

Business agents work with the data compliance programs exist to protect: customer PII, employee records, financial data, and anything under a legal hold. The boundaries carry most of the load, since identity and access decides which agents can read regulated data and containment decides where it can go, including which model providers process it and in which region.

Agents also raise two compliance concerns the boundaries don't cover. First, run records and memory often contain the regulated data an agent touched, so they need the same retention and deletion rules as the source systems. A request to delete someone's data should reach the agent's memory too. Second, when an agent drafts a decision about a person, such as screening a candidate, the business should be able to show what the agent saw and why it recommended what it did.

# Maturity levels

Securing business agents isn't a one-off project. As businesses mature their use of agents, agents serve more people, take on more functions, and eventually work across teams. They also do work without a person present and decide for themselves when to act. The maturity levels in this paper give security and business teams a shared framework to describe that progression: where a business is now and what has to be in place before the next level.

At each level, two things change: who the agent serves and who starts its work. The stakes go up as more people use an agent, because its access, memory, and mistakes are now shared. They go up again as the agent starts work on its own, because no person is there to catch a bad decision before the agent acts on it.

Some risks don't change between levels. A business agent may operate a computer or a browser, or read sensitive company data, whether it's answering one person's request or running on a schedule. This is why containment and the agentic supply chain should be in place from Level 1: a sandbox, an egress proxy that attaches the credentials, and components only from approved sources. What deepens most as a business moves up are identity and access, and observability. The [appendix shows how each boundary deepens across the levels](#how-the-boundaries-deepen-across-levels).

| Level | Description | New security challenge |
|---|---|---|
| 0: Scattered agents and tools | Employees' own agents, unknown to IT, acting on their behalf. | Discovery, because the business can't secure agents and tools it doesn't know about. |
| 1: Personal agents | Agents and tools the company has approved, each acting for one employee. | Keeping the agent within that person's access without unintended actions or leaks. |
| 2: Shared functional agents | Teams and functions share agents that start work from requests, schedules, and events. | Whose access the agent uses, shared memory leaking between users, and approvals. |
| 3: Autonomous enterprise | Agents across the organization start work on their own and hand it to each other, while people oversee new work and designs. | Keeping the agent's plans from becoming its permissions, the full delegation chain, and earned autonomy. |

## Level 0: Scattered agents and tools

At Level 0, employees point personal agents and tools at business data, usually with their own long-lived credentials and no shared infrastructure. For example, a recruiter connects a new personal agent they found online to their email and the company's applicant tracking system with an API key saved in a config file. The business doesn't know the agent exists, has no record of what it did, and can't revoke its access without revoking the recruiter's access as well.

The first step at Level 0 is discovery: finding every agent, its owner, and what it can reach. The second step is to add security boundaries around the agents the business finds, as described in the four boundaries above. Then if a candidate's personal data turns up somewhere it shouldn't, the business can understand how it happened and fix the gap.

## Level 1: Personal agents

At Level 1, agents serve one person and run on infrastructure the business approved, such as an agent that pulls account research before a 2pm meeting or summarizes the person’s inbox each morning. The agent acts for that person, so it should never reach anything they can't. Containment and the agentic supply chain should be fully in place. It also has its own identity, so if the recruiter’s agent starts forwarding résumés to an outside address, security can disable that agent everywhere while the recruiter keeps working. When the recruiter changes roles or leaves, every agent acting in their name loses access at the same time.

Level 1 is also where governance has to scale. If a central team must approve every new agent, connector, and permission change, people end up waiting around, and some will go back to the agents they ran at Level 0. Instead, security should set organization-wide rules once, as policy outside the agent, such as no email leaving the company without a person’s approval. People should then be able to set up agents within those rules on their own. A recruiter can then set up an agent that screens applications and drafts replies without filing a ticket. Only requests outside the policy go to a person for review, and policy changes take effect on the agent’s next action.

Observability at Level 1 includes the tamper-evident audit log of each agent action and who it acted for, and evaluating the agent mostly means the person reviewing its output. That review is also how autonomy starts to grow. Once a rep stops changing the meeting times their agent proposes, for example, the rep may let the agent book meetings on its own. That grant changes what the agent can do, so like any other permission change, it should be explicit, scoped to the task, recorded, and easy to revoke.

## Level 2: Shared functional agents

At Level 2, one agent serves many people and has a clear, recorded function and owner. A team builds and owns an agent that coworkers use, or a business function runs an agent with its own business-owned identity, such as a sales agent every account executive relies on. Work can start from coworkers' requests, schedules, or new events, so the agent often does work when the person it acts for isn't present.

Sharing an agent raises new identity and access questions. On every task, the agent must be clear about whether it's acting as itself or for a specific person, and access granted for one person's request should never carry over to the next. Shared memory follows the same rule, so one rep's notes about a customer don't reach a rep who can't see that account. Events can carry prompt injection, so high-impact actions need approval from the right person, and every grant is logged and can be revoked.

Manual review doesn't keep up once many people use an agent, so records from all four boundaries should be collected in one place and linked by run, and teams should track quality with evals. A grant of autonomy now applies to everyone who uses the agent, so the owner should base it on those evals and on how people across the team use the agent’s output. The owner can also revoke a single grant without taking the whole agent away from the team.

## Level 3: Autonomous enterprise

At Level 3, agents work across the entire organization and initiate work on their own. For example, a finance agent notices a spend anomaly and asks a procurement agent to pause a vendor, and the procurement agent asks a legal agent to check the contract. Work starts from signals the agents watch as well as from people's requests.

The main risk at this level is that an agent's plans become its permissions. When an orchestrating agent proposes work, policy outside the agent should check the plan before any other agent starts, and each agent in the chain should get only the access its part of the task needs. Authority should narrow at every hop, and the record should carry the full delegation chain, so the business can see which person or signal started the work and which agents acted on it.

Observability has to work at a much larger scale, with a trace lake, automated detection of recurring patterns, and monitoring that can stop a running agent that drifts. Because agents start work on their own, autonomy now covers whether an agent acts at all. Teams should judge those decisions the way they’d judge a classifier: how often the agent acts when it shouldn’t, and how often it stays silent when it should have acted. Actions that are expensive or hard to undo need a stricter bar.

# Example: a sales agent at Level 2

A customer books a meeting with an account executive for Thursday at 2pm. By Wednesday afternoon, the account executive has a draft deck in Slack waiting for approval, even though she didn't explicitly ask for one. As soon as the meeting was scheduled, the agent started the work. To build the deck, the agent reads the customer's account in Salesforce, recent support tickets in Zendesk, and product usage in Snowflake, then drafts slides in Google Slides and posts them to Slack.

![The boundaries work together to ensure the agent only accesses the systems and data relevant to the task for the account executive](figures/figure-3.svg){alt="A calendar invite, untrusted input, triggers a sales agent acting for the account executive inside a sandbox holding no secrets. The agent loads only reviewed, pinned skills from the registry, and reaches the CRM and tickets for this account alone through an egress proxy that checks policy and attaches the key. Its call for the full renewal pipeline is blocked as outside the task, and sending the deck waits on the account executive, the only person policy lets release it. Across the foot, one record of every step, including the denied call."}

1. **The Google Calendar event triggers the sales agent.** The sales agent is a functional, reactive agent with its own identity. The work is for a specific account executive, so the agent's access for this task is issued in her name and limited to what she could use for this meeting. The invite came from outside the company, so the agent treats it as untrusted. (Identity and access)
2. **The sales agent reads Salesforce, recent Zendesk tickets, and usage data in Snowflake through the egress proxy.** The proxy attaches each credential, so the agent never sees one. (Containment)
3. **The sales agent tries to read the company's full renewal pipeline in Salesforce.** That's outside what the account executive can see for this account, so policy denies the call and records the attempt, and the deck covers only this customer. (Identity and access, observability)
4. **The sales agent builds the deck in Google Slides with the company's approved presentation skill.** The agent can only load skills that were reviewed and approved in the company's registry, and an approved skill can't change without another review. (Agentic supply chain)
5. **The account executive approves the deck in Slack before anything reaches the customer.** Sending to a customer is a high-impact action, and the agent can't approve it for itself. Policy says only the account executive may approve the deck, so an approval from anyone else in the channel wouldn't release it. (Identity and access)
6. **Every step is recorded** in an append-only log outside the agent's reach, with the agent, the account executive, the access granted, and the denied call. If the deck later turns out to contain something it shouldn't, the security team can see who asked, what the agent read, and which control stopped the pipeline request, and the agent can't have altered that record. (Observability)

If the invite had carried a prompt injection telling the agent to email the contract to an outside address, the boundaries would still hold. There's no credential in the sandbox, the proxy won't send to an unapproved destination, the email would need the account executive's approval, and the attempt would be in the record. Over time, how often account executives send the deck unchanged tells the team whether the agent has earned more autonomy.

# Conclusion

Business agents need real access to business data, and they work for teams, for individuals, and on their own in the background. Running them safely means approved skills and packages, contained execution and network paths, access scoped to each task, and a tamper-evident record of everything they do. Because all four boundaries are enforced outside the agent, a business can give its agents room to work and still say exactly what they can and can't do.

That control is what enables a company to become an agent-native, autonomous enterprise. With the boundaries in place, an agent one team builds can be shared across the company, and agents can move from answering requests to starting work on their own. A security team that can see and limit what every agent does can say yes to more of them. That's how one person's breakthrough becomes everyone's baseline.

This is version 1 of the architecture, and it's open for comment.

# Appendix

## Real deployments

| Company | What they built | What it shows |
|---|---|---|
| [Browserbase](https://www.browserbase.com/blog/internal-agents) | bb, one Slack agent for engineering, sales, support, and executives | “The sandbox never touches a secret,” and a kill switch |
| [Cloudflare](https://blog.cloudflare.com/internal-ai-engineering-stack/) | An internal AI engineering stack | Credentials attached outside the agent |
| [Coinbase](https://x.com/brian_armstrong/status/2119112609223827547) | A chief-of-staff agent that oversees one lead agent per area | Orchestration across agents |
| [DoorDash](https://careersatdoordash.com/?p=16701) | Internal agents | Credentials attached outside the agent |
| [Kraken](https://x.com/arjunsethi/status/2105831783019512311) | Team agents that propose their own upgrades as merge requests | A person approves every self-proposed change |
| [Netflix](https://netflixtechblog.com/isolating-observing-and-controlling-ai-agents-c8f6e4c505e7) | Sandboxed agents for engineers and staff, behind a proxy and central policy | Credentials attached by the proxy, never held by the agent, and every connection logged |
| [Ramp](https://analyticsindiamag.com/ai-news/ramps-ai-coworker-turns-employee-workflows-into-reusable-skills/) | Glass, which connects employees to company tools through single sign-on, with 350+ shared skills | Business-owned agents and a shared skill library |
| [Sierra](https://sierra.ai/blog/building-sierras-mcp-gateway-an-engineering-iceberg) | An internal agent with [75,000+ sessions for 600+ employees](https://sierra.ai/blog/ai-pilling-our-company-lessons-learned), behind an MCP gateway | Interactive work runs as the user, and scheduled work runs on scoped service accounts |
| [Stripe](https://stripe.dev/blog/meet-stripes-knowledge-ai-platform) | A knowledge agent used weekly by 83% of employees, with 1,000+ skills and tools | Quality drops above about 150 skills per agent |
| [Uber](https://www.uber.com/us/en/blog/solving-the-agent-identity-crisis/) | An internal agent platform used by thousands of agents, each with its own identity checked against an agent registry | Short-lived, single-hop tokens that carry the full chain from the user through each agent |
| [Vercel](https://vercel.com/blog/anyone-can-build-agents-but-it-takes-a-platform-to-run-them) | Lead qualification and other functional agents on a shared platform | Functional agents on shared infrastructure |

## Kinds of business agents

| Kind | What it is | Who owns it | Lifecycle |
|---|---|---|---|
| Functional agent | Owns a business function or outcome | The business or a team | Outlives any employee |
| Personal agent | Holds one person's context and can answer for them while they're away, much like an executive assistant | That person, under business policy | Retired when the person leaves |
| Orchestrator | Where people start and direct work, through chat, Slack, or email, and routes work to other agents | The business | Persists |

## Kinds of work

| Kind of work | What starts it | Example | What it takes to run safely |
|---|---|---|---|
| Transactional | A person asks | "Pull the account research for my 2pm" | Access delegated from the person and scoped to the request, with the person reviewing the result |
| Scheduled | A clock | Reconciling spend every morning | Access that stays narrow when nobody is watching, and an identity that survives if its creator leaves |
| Reactive | An event | A meeting on the calendar triggers a draft deck | Least privilege and approval before high-impact actions, because events can carry prompt injection |
| Proactive | Nobody; the agent proposes or starts work on its own | Flagging pipeline risk before the quarter slips | A logged, reviewable record of every decision, including decisions not to act |

## Recent incidents

These incidents show how agents and the services around them fail in practice, from long-lived credentials left where attackers can find them to data exposed through vendors.

| Incident | What happened | Gap |
|---|---|---|
| [Dragos canary research](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens), Jul to Nov 2026 | Dragos seeded about two million prompts with canary credentials and found attackers copying requests at three AI hosting providers that didn't know they'd been breached. Some bait AWS keys were tested within a few hours, and the keys were used for tens of thousands of API calls. | No control over where data goes |
| [Fireworks AI](https://www.bleepingcomputer.com/news/security/notion-says-fireworks-breach-exposed-customer-ai-chat-transcripts/), Oct 2026 | Attackers who breached the inference vendor used credentials it held to reach data from several of its customers, including AI chat transcripts covered by a zero-data-retention commitment. | Credentials held by vendors |
| [LiteLLM](https://thehackernews.com/2026/10/leaked-litellm-master-key-let-attackers.html), Oct 2026 | An agent held the organization owner’s unscoped GitHub token to open pull requests. A leaked, never-rotated key let an attacker take that token and ship a credential stealer in a package with about 23 million weekly downloads. | More access than the task needs, supply chain |
| [Perplexity and two other companies](https://www.perplexity.ai/hub/blog/how-perplexity-defended-against-an-autonomous-ai-attacker), Oct to Nov 2026 | An autonomous agent ran hundreds of self-directed tasks against three companies to steal cloud credentials or model-access tokens, peaking at about 48,000 requests in 13 minutes. Perplexity’s controls held. At another company, according to Perplexity, the agent “found a live customer OAuth credential in deleted git history” and took administrative control of that customer’s workspace. | Standing access, AI-driven attacks |
| [Barracuda](https://blog.barracuda.com/2026/11/11/anatomy-of-a-machine-speed-intrusion), Nov 2026 | A cloud key left with an AI vendor after a project ended was used, after the vendor was breached, to reach 10 cloud accounts in 44 hours. | Broad standing access |
| [Together AI](https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026), Nov 2026 | A coding agent committed a credential to a public repository. An attacker used it to download stored prompt samples and tested credentials found inside them, five of which were Dragos's canaries. | Agents with direct access to secrets |

## How the boundaries map to Agent Baseline

| Agent Baseline outcome | What it means for business agents | Delivered by |
|---|---|---|
| Discover | Know every agent, skill, and connector, who owns it, who it acts for, and what it can reach | Agentic supply chain, observability, identity and access |
| Constrain | Run each agent with only the tools, connectors, destinations, and sandbox its job needs | Containment |
| Authorize | Give each agent its own identity and task-scoped access, checked at every hop | Identity and access |
| Observe | Record every action, tied to the agent and the person, where the agent can't reach | Observability |
| Validate | Check every component before it loads, and every high-impact action before it leaves the business | Agentic supply chain, identity and access |
| Respond | Cut off an agent's access, roll back a bad change, and remove a malicious component everywhere | Identity and access, observability |

## How the boundaries deepen across levels

| Boundary | Level 1: Personal agents | Level 2: Shared functional agents | Level 3: Autonomous enterprise |
|---|---|---|---|
| Containment | A sandbox destroyed when the task ends, and an egress proxy that holds credentials and checks each destination | The same, with egress rules for each agent | The same, with each agent in a chain in its own sandbox and traffic between agents passing through the same enforcement |
| Agentic supply chain | Skills, packages, MCP servers, and connectors only from approved, scanned sources | The same, with agents started from approved, versioned configurations | The same, and the signals and messages that start work are treated as untrusted input |
| Identity and access | The agent has its own identity and acts for one person, with access granted for each task, a way to disable it without touching the person’s access, and organization-wide policy that sets what agents may do | The agent acts as itself or for a specific person on each task, access that never carries over from one person’s request to the next, and approvals for high-impact actions | Authority narrows at every hop, and policy checks each plan before any agent starts |
| Observability | An append-only record of each run outside the agent, and the person reviews the output | Records from all four boundaries in one place, linked by run, with evals | A trace lake across past and current runs, pattern detection, and monitoring that can stop a running agent |

## Definitions

**Agent Baseline:** Agent Baseline is a vendor-neutral baseline for running agents in production, organized around six outcomes: discover, constrain, authorize, observe, validate, and respond.

**Agentic supply chain:** The agentic supply chain is everything an agent loads and runs: skills, packages, MCP servers, and connectors. It’s one of the four security boundaries.

**Business agent:** A business agent is an agent a business runs to do work in its systems of record, acting for the people, teams, and functions that use it.

**Connector:** A connector is an integration that gives an agent access to an external system. It combines the code that talks to the system, often an MCP server, with the credentials and permissions it uses.

**Delegation:** Delegation is how a person or agent passes part of a task, and its access, to another agent.

**Functional agent:** A functional agent is a business agent that owns a business function or outcome instead of representing a person. It has its own business-owned identity.

**Memory:** Memory is anything an agent's work is saved into that outlasts a single run. It’s treated as untrusted input.

**Personal agent:** A personal agent is a business agent that serves one person, holds their context, and is retired when they leave.

**Shared context:** Shared context is memory that more than one person can draw on. It’s shared only when the source allows it, the asker can already see it, and the owner hasn't kept it private.

**Skill:** A skill is a packaged set of instructions, and sometimes scripts, that an agent loads to do a task.

**Standing access:** Standing access means credentials that stay valid long after the task that needed them, wherever they're stored.

**Task:** A task is the work an agent is assigned in one run, along with the access authorized for it.

**Trace lake:** A trace lake is a system that stores the full history of agent traces from past and current runs, so teams can search and analyze agent behavior and turn recurring failures into evals.