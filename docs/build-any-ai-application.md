# Build Any AI Application

## 1. Overview

Every founder feels the pressure to put AI to work in their business. Most of them are failing at it because they are choosing between two broken approaches. The first mistake is running your business by hand out of a chat window: pasting context into Claude, ChatGPT, or Gemini, tweaking prompts on the fly, getting a passable answer, and watching the entire workflow vanish the moment you close the tab. You're an idiot if you run a company by hand, and prompting in a chat box is just that. The second mistake is hiring an engineering team to build bespoke custom software before you even know what your process is. That choice buys you six months of burn and a brittle application that breaks the first time your workflow changes. What is missing is a repeatable factory pattern that lets a founder with focus and determination turn a business process into a durable AI application without writing traditional software.

This document gives you the production line for building any AI-native application directly inside a repository of structured Markdown files, governed by explicit contracts and enforced by deterministic Python or TypeScript scripts. Instead of building a bespoke database and custom screens by hand, you store your global context, business processes, document formats, client records, and agent skills in a Git repository. Modern coding agents already know how to read, write, search, and version-control a repository. When you give those agents a strict contract, they run the stations on your line while you set the intent and approve the output.

Deploying this approach follows a strict sequence. First, you pick one AI environment - Claude, OpenAI, or Gemini - and optimize your entire repository for it.  (We can give you a long justification on why we don't recommend spening time on vendor neutrality.  Interestingly, this comes later.)  Second, you run the `setup-application` skill in this repository. That skill interviews you, writes your global context in the root `AGENTS.md` file, maps your workflows into task-by-task process documents in `process/`, defines the data contracts in `formats/system/` and `formats/clients/`, fills the shared records in `system/`, wires up your folder-level agent rules and operational skills, and generates the verification script in `scripts/check.py`. Third, you run your business through those skills and watching where you have to step in and edit by hand. Every time you catch yourself fixing the same mistake twice, you feed that observation into `improve-process`, which upgrades your processes, formats, skills, and scripts in one coordinated pass.

---

## 2. Philosophy

Anyone can build an AI-native application and run a company on it. You do not need a computer science degree, a technical background, or a venture check. The only requirements are focus and determination; everything else is irrelevant. What separates a toy prompt from a real business system is whether you run a disciplined factory line or improvise by hand. Eleven rules govern the line.

### 2.1. Pick an AI and Optimize for It

Founders love to talk about staying "vendor-neutral" so they can swap Claude for ChatGPT or Gemini next quarter. That's will waste your time at an early stage.   When you choose vendor neutrality, you choose the lowest common denominator: you give up native slash commands, artifact rendering, project memory, subagent orchestration, and workspace integrations just to preserve a theoretical migration you will probably never run. The simplification and speed you get from going all-in on one vendor's environment wildly outweighs the benefit of staying neutral. Pick one AI, commit to its native tools, and let your application will be FAR more impactful FAR sooner.

### 2.2. People: Set Intent, Supply Original Thought, and Approve Results

The model will alwasy provide the first draft and the structure. You are the intent, the original thought, and the final decision. Left to itself, an AI converges on average ideas and safe, repetitive prose. It is great at beating the blank page, sketching options, organizing outlines, checking rules against a style guide, and producing well-defined derivative work. It cannot supply your lived experience, your business judgment, or a point of view you actually stand behind.

Because people remain accountable for what ships, an agent is never an actor in the record. Every governed document in the repository carries the human operator's email address in `created_by` and `updated_by`—never an agent name like `claude` or `codex`. And an agent never approves its own gates. Approval is an explicit human act written into the repository, and silence never counts as a yes.

### 2.3. The Repository Holds the Record

If a decision only exists in a chat thread, a Slack message, or a meeting transcript, it does not exist. Every task of work must end in a durable, formatted document saved in the repository. Chat sessions are temporary working memory. Slide decks, shared previews, and exported PDFs are derived views. A person or a fresh agent session with zero memory of the conversation that produced a file must be able to pick up the work from the repository artifact alone.

### 2.4. Grounding Over Invention

Left alone, an LLM will happily invent a metric, a customer quote, or a contract term just to make a template look finished. In a business application, hallucination is poison. The rule on our line is absolute: never invent a fact, a reason to believe, a signature phrase, a client reaction, or a commercial term. Every claim requires a source. When a source is silent or two sources disagree, the agent writes `None` in the field and opens a client issue in GitHub (through `scripts/client-issues.py`) naming who must supply the answer and what the next step is.

### 2.5. History Is Append-Only; Nothing Is Deleted

You never delete a client folder, a catalog item, a past plan, a built deliverable, or a recorded decision. If a client leaves or a catalog type is retired, you move it to `archive/`. Before you rewrite a rolling plan, you copy the current one unchanged to `prior-plans/<YYYY-MM-DD>.md`. If you reverse a decision in a client's `decision-log.md`, you add a new dated row explaining the reversal; you never delete or rewrite the old row. If a planned deliverable is dropped, its status becomes `cancelled`. Your repository is your institutional memory, and you do not shred the ledger.

### 2.6. A Task Is Governed by a Process Document, and Every Task Is Small Enough to Hand Off

You do not ask an agent to "run marketing" or "manage onboarding" in one giant prompt. Every workflow is broken down in a governing process section inside a lifecycle stage file under `process/` into an ordered list of discrete tasks—the same way we break a software product into atomic features mapped to detailed personas and clear outcomes. Each task declares its Type (how much human attention it takes), the role that owns it, what happens inside the task, its graduation criteria, and where the path branches. A task starts when the one before it graduates. And each task is sized so a fresh agent can read the inputs, execute the skill for that task, stop at a real stopping point, and hand off a clean artifact to the next station on the line.

### 2.7. One Agent Does the Work, One Checks It

An agent that checks its own work inside the same conversation that wrote it will repeat the exact same blind spots that caused the mistake. So the agent that writes an artifact never grades it.

Instead, a second agent in a clean context inspects the finished artifact against the process and format contracts without seeing the messy drafting chat. The checker never fixes the file itself; it returns findings so the writer fixes them and the checker reviews again.

### 2.8. Improving the Process Is Part of the Job

It is your job to automate your job. When an agent makes the same mistake twice, or when you have to manually rewrite the same section every week, you are looking at a defect in your process, your format contract, or your skill. Do not fix it by hand and move on. Your core operating loop as a founder is watching what works and what creates friction, then feeding that observation straight into the `improve-process` skill. That skill traces which mechanisms need to change, proposes the upgrade, and tightens the factory line so you never make that manual edit again.

### 2.9. Autonomy Is Granted Explicitly, Task by Task

Autonomy is granted when a task is defined, by its Type, and never assumed. A `Manual` task is done by a person; an `Agent Interactive` task is done by an agent while a person takes every material decision. Only a task written as `Agent On Demand`, `Agent Scheduled`, or `Agent Triggered` runs unattended, and such a task is fully trusted: its skill never asks a question and never skips a client for lack of input; it completes the task and commits the result, or it fails loudly to the role that owns the task. Anything that needs a person is `Agent Interactive`. To give an agent more autonomy, you change a task's Type through `improve-process`, where the change is reviewed like any other.

### 2.10. A Workflow Is Done When Its Outcome Is Measured

A workflow is not finished just because an artifact was generated or published. It is finished when it reaches the real world, its outcome is measured, and those results are written back into the repository to drive the next cycle of planning.

### 2.11. Ask the Record Before You Ask the Operator

Every question an agent asks the operator costs attention and is evidence of a gap in the line. So before an agent asks, it checks the record: a subagent reads the client's `decision-log.md` to see whether a decision already made answers the question or gives enough confidence to proceed without one. Only when the record is silent does the agent ask.

Every question that is asked beyond what the skill explicitly requires is written to the question journal in `system/`. A journaled question is never closed by answering it in the session; it is closed by the process or prompting change that makes the question unnecessary. A question that recurs after it was acted on is a defect in that change.

---

## 3. Using Repositories ("What We Get for Free" with Git and GitHub)

AI labs spent billions of dollars training Claude Code, OpenAI Codex, and Gemini to be world-class software engineers. Because of that training, these agents are natively built to navigate directory trees, search across hundreds of files in milliseconds, make surgical edits to text files, and run Git and GitHub commands.

When you build your business application inside a Git repository hosted on GitHub, you are putting the AI on its home turf. You get a rock-solid enterprise control system—cloud backup, complete change history, line-by-line audit trails, permission controls, and automated quality gates—for free. Best of all, you do not have to become a software engineer or memorize Git commands to use it. You tell the agent what to do through your skills, and the agent handles staging, checking, committing, branching, and pushing for you.

### 3.1. The Few Repository Concepts an Operator Needs to Know

While the agent handles the mechanics, you need to understand four concepts so you know what the machine is doing on your behalf:

* **Working Copy vs. GitHub:** Your **working copy** is the folder of files sitting on your computer right now while you and the agent work. **GitHub** is the master vault in the cloud where the official version of the repository lives. When an agent "pulls," it grabs the latest files from GitHub; when it "pushes," it sends your saved work up to the vault.
* **Commits (Save Points with Receipts):** A **commit** is a permanent snapshot of changes across one or more files. Unlike hitting Save in a word processor, every commit carries a receipt: who made the change, the exact timestamp, a short message explaining what changed, and the exact lines added or removed. Paired with our rule that `check.py --staged` verifies `updated` and `updated_by` in every modified file's header, you always know who changed what and when.
* **Branches and Pull Requests (Safe Sandboxes):** A **branch** is a parallel copy of the repository where an agent can make big changes—like running `improve-process` to overhaul a workflow—without touching your live operations on the `main` branch. A **Pull Request (PR)** is the review screen on GitHub that shows you the exact before-and-after diff and lets you approve and merge the changes once they pass every check.
* **Automated Checks (CI and Diff Review):** GitHub can run `python3 scripts/check.py` automatically on every Pull Request, alongside automated diff reviewers like `.cursor/BUGBOT.md`. If an agent or an operator tries to save a file with a missing section, a misspelled vocabulary value, or a broken reference, the check blocks the merge until it is fixed.

---

## 4. Using Markdown as a Storage Medium

### 4.1. Why Markdown

Traditional software forces you to store data in a SQL database that humans cannot read without custom screens, and then write thousands of lines of glue code so humans and AI models can talk to that database. That is bespoke overhead you do not need.

AI models speak Markdown natively. They were trained on billions of Markdown documents, which means they read, reason over, and write Markdown with higher accuracy and lower token cost than bloated JSON payloads or custom database layers. At the same time, Markdown is plain text that any human founder can read and edit in any text editor. When you use Markdown as your storage medium, you and your agents read and write the exact same files.

### 4.2. Turning Markdown into a Structured Database

Unstructured Markdown notes turn into a swamp fast. To make Markdown work like a relational database, every governed document in the repository follows four strict rules enforced by `formats/` and `scripts/check.py`:

#### The Standard Header (YAML Front Matter)

Every governed document opens with a standardized YAML block at the very top of the file—its database ID card:

```yaml
---
title: Acme Corp — Client Profile
format: clients/client
format_version: 2
client: acme-corp
created: 2026-10-20
created_by: founder@company.com
updated: 2026-10-20
updated_by: founder@company.com
---
```

* `title` is the human-readable name of the document.
* `format` names the exact contract by its path relative to `formats/` without `.md`, such as `formats/clients/client.md` (`clients/client`) or `formats/system/users.md` (`system/users`).
* `format_version` is the integer version of that format contract.
* `client` (when inside a client folder) matches the folder's slug.
* `created`, `created_by`, `updated`, and `updated_by` record the dates (`YYYY-MM-DD`) and the human operator's email address. An agent name is never allowed here.
* Only documents that move through a production pipeline (like a built content piece or deliverable) add a `status` key in front matter.

#### Headings as Database Fields

Below the header, Markdown headings (`#`, `##`, `###`) act as strict database columns in a fixed order:
* In a **single-record document** (like `client.md`), `#` headings are top-level sections (`# General Information`, `# Business Overview`, `# Business Problem`) and `##` headings are individual fields (`## Name`, `## Website`).
* In a **multi-record document** (like a topic catalog, a persona list, or a weekly plan), each `#` heading is a record's unique name, and the format's sections shift down one heading level underneath it.
* Short repeated rows use standard Markdown tables with fixed column headers.

#### Explicit Sentinels (`None` and `—`) and Relational References

You never delete a required heading because you do not have the answer yet. An empty section must hold the single word `None`. An empty cell in a Markdown table must hold `—`. That way, both a human and `check.py` know the difference between "we do not have this fact yet" and "the agent forgot to write the section."

Documents link to each other just like foreign keys in a database:
* **Files** are referenced by their slug (the filename without `.md`).
* **Records inside a multi-record file** are referenced by their exact heading text.
* **Controlled vocabularies** are written using the exact Display Name listed in the governing format's `Vocabularies` table.

#### Format Versioning (`format_version`)

Businesses evolve, and your document schemas will evolve with them. Every format file declares its current version number in its title line (`# Format: client (version 1)`). When you use `improve-process` to add a field to a format, the skill bumps `format_version`, updates all active documents of that format to match, and updates `check.py` in the same commit. Frozen historical snapshots (like files in `prior-plans/`) keep the `format_version` they were written under so you never rewrite history.

---

## 5. Mechanisms: Precedence and Order of Creation

### 5.1. How the Mechanisms Fit Together (Precedence and Creation Order)

An AI application in this framework is built from seven interlocking mechanisms. The order in which `setup-application` builds them when you start a repository is the exact order of authority when two files disagree:

| Order | Mechanism | Location | Role on the Factory Line | Precedence Rule |
| --- | --- | --- | --- | --- |
| **1** | **Global Context** | Root `AGENTS.md` | Defines what the application is, what is out of scope, the target AI environment, and the rules that apply everywhere. | Governs the entire repository. No nested file, process, or skill may violate it. |
| **2** | **Processes** | `process/*.md` | Lifecycle stage files that define the business workflows task by task: each task's Type, Owner Role, work, graduation criteria, branching paths, and one skill (or script) per task, plus the system of record and supervisor role. | States business intent. Governs what skills must do, subject to the data structures allowed by Formats. |
| **3** | **Formats** | `formats/system/*.md`, `formats/clients/*.md`, and `formats/external/*.md` | Defines the exact schema—headers, sections, vocabularies, and rules—for every document type in the repository. | **The format wins over skills and processes** on what a document holds. If a process needs a new field, update the format first. |
| **4** | **Subtree Agents** | `<dir>/AGENTS.md` | Defines local guardrails for agents working inside a specific directory (`process/`, `formats/`, `clients/`, `system/`, `docs/`). | Adds stricter rules for its folder; never relaxes the root `AGENTS.md`. |
| **5** | **Skills** | `<skills-dir>/<name>/SKILL.md` | Defines the step-by-step procedure an agent runs when invoked to execute a task of a process. | Operates strictly inside `AGENTS.md`, `process/`, and `formats/`. If a skill disagrees with a format, fix the skill. |
| **6** | **Deterministic Scripts** | `scripts/*.py` (or `.ts`) | Enforces format schemas, reference resolution, header attribution, and skill links mechanically. | The automated gatekeeper. No skill run or commit is complete until `check.py` exits with zero errors. |
| **7** | **Client, Catalog & System Data** | `clients/<slug>/`, catalogs, `system/` | Holds client records and the shared application records: users (with assigned clients), roles, external-system guidance, the organization's identity and its standard legal document set, the application backlog, the management checklist, the work layer, and the question journal. | Must conform 100% to `formats/` and pass `scripts/check.py` at all times. |

### 5.2. Global Context (Root `AGENTS.md`)

The root `AGENTS.md` file is the master contract for your application. Every agent session loads it first, and its rules stay in force for every prompt across every folder.

In our framework, the root `AGENTS.md` is governed by `formats/system/global-context.md` and contains six mandatory sections:
1. **`# Application Overview`** — A blunt, clear statement of what this application does, who operates it, and the business outcomes it produces.
2. **`# Scope and Out of Scope`** — Two explicit subsections (`## In Scope` and `## Out of Scope`) drawing a hard boundary around what belongs in this repository versus what happens upstream, downstream, or in external systems.
3. **`# Target AI Environment`** — Names the single AI vendor environment this repository is optimized for (`Claude`, `OpenAI`, or `Gemini`), how skills are invoked in that environment, and which native capabilities (like Claude Artifacts, Codex terminal workflows, or Gemini workspace tools) the application uses. This choice also fixes the skills directory. This document writes that directory as the placeholder `<skills-dir>/`; the final path is resolved per target AI environment in the table in Section 7.2.
4. **`# Before You Act`** — The mandatory reading sequence every agent follows before touching a file:
   1. Read `process/README.md`. Read the process section in the lifecycle stage file under `process/` when one governs the work. The skills that ship with the template carry their own task rules.
   2. Read `<skills-dir>/README.md` and invoke the matching skill by name rather than improvising.
   3. Read `formats/README.md` and the governing format contract in `formats/` before writing or editing any document.
   4. Read `scripts/README.md` before running verification scripts.
5. **`# Every File`** — Universal data hygiene rules: standard YAML headers, human operator emails in `created_by` and `updated_by`, `None` for empty sections, resolving references, and running `python3 scripts/check.py` before finishing.
6. **`# Never`** — The systemic hard lines no agent or operator may ever cross (never deleting records instead of archiving, never inventing facts or decisions, never storing credentials or payment details, never keeping or sending a shared or client login outside the password manager, never letting third-party personal data into the repository, never changing a client's fee or passing on a third-party cost without the client's written agreement on record, never sending client material to an AI service that is not an `Active` `AI` record in `system/external-systems.md`, never cross-referencing between isolated client folders).

### 5.3. Process Definitions (`process/` and `formats/system/process.md`)

Before you design a database table or write an agent prompt, you have to define how the work actually moves through your business. The skills that ship with this template already carry that definition for setup, upgrade, improvement, client onboarding, issue review, users, integrations, training, the backlog, and the question journal. Workflows added for the business are grouped into **lifecycle stage files**: one file per customer lifecycle stage at the root of `process/`, such as `marketing.md`, `sales.md`, `onboarding.md`, `account-management.md`, or `delivery.md`. Lifecycle stages are optional and named however the operator decides. Each file opens with `# Lifecycle Stage: <slug> (version N)` and holds one or more `# <Process Name>` sections, each a core activity of that lifecycle stage, governed by `formats/system/process.md` and indexed in `process/README.md`. A process name is unique across `process/` and is how roles, the question journal, and each client's `process-runs.md` refer to it.

Every process section follows a strict, machine-checked structure built around discrete, handoff-sized tasks:

* **`## Purpose`** — What the process achieves.
* **`## Scope`** — Where the process's boundaries start and stop.
* **`## Target Scope`** — What the process runs against: `Client`, `Prospect`, `Management`, or `Application`.
* **`## Supervisor Role`** — The one role in `system/user-roles.md` responsible for checking that the process is executed properly. The supervisor checks; the task owners do the work.
* **`## Cadence`** — What triggers the process or how often it runs.
* **`## Default Cadence`** — How often the process is due by default: `On Demand`, `Daily`, `Weekly`, `Monthly`, `Quarterly`, or `Annually`.
* **`## System of Record`** — Declares where the state of items moving through this process is modeled:
  * **`Repository Markdown`** when items are tracked natively as Markdown files in this repository (naming the directory and governing formats, such as `clients/<slug>/`). Each client's run is an `# In Flight` row in `clients/<slug>/process-runs.md`.
  * **`External System`** when state lives in an external tracker like Jira, Linear, HubSpot, or Salesforce—including the direct URL to that system and how repository artifacts link to external ticket or record IDs.
* **`## Inputs`** — The exact documents, contracts, or external signals required to start.
* **`## Tasks`** — The task-by-task factory line. Each task is a `### Task N: <Task Name>` section, numbered from 1, containing six required fields, plus a seventh on a `Code` task. A task starts when the one before it graduates; Task 1 starts as the Cadence and Inputs say. A skip or a later entry point is written in an earlier task's Branching, in a "Runs only when ...; otherwise ..." sentence in the Description, or in the Cadence.
  * **`#### Type`** — How much human attention the task takes: `Manual` (a person does the work), `Agent Interactive` (an agent does it and a person takes the decisions), `Agent On Demand` (a person only triggers it), `Agent Scheduled` or `Agent Triggered` (unattended, on a schedule or an event), `Agent Review` (a fresh-context agent reviews an earlier agent task), or `Code` (a script or workflow).
  * **`#### Owner Role`** — A list of role slugs from `system/user-roles.md`. The first role owns the task (users who hold it are the default assignees) and later roles are backups the owner coordinates outside the system. On a task an agent or code runs, the owner is the role that triggers it and receives its failures.
  * **`#### Description`** — What happens in this task and what decisions are made.
  * **`#### Graduation Criteria`** — The exact proof, `check.py` validation, or human approval required to mark the task complete and hand off to the next task.
  * **`#### Branching and Terminal Paths`** — Where work goes when it does not move straight to the next task. Real business processes branch: a deal moves to `Closed Won` or `Closed Lost`; a proposed deliverable is `Approved`, `Rejected`, or `Deferred`; an onboarding check passes or returns to upstream. Every valid branch and terminal state is named here explicitly, and a branch that hands work to a person sends the run to a `Manual` or `Agent Interactive` task.
  * **`#### Skill`** — The one skill in `<skills-dir>/` that carries out the task, optionally with its mode, on every Agent Type, or `None` on a `Manual` or `Code` task.
  * **`#### Code`** — Only on a `Code` task: the script (`scripts/<file>.py <subcommand>`) or workflow (`.github/workflows/<file>.yml`) that runs it.

  The schedule or event that runs an `Agent Scheduled` or `Agent Triggered` task is not written in `process/`: it is a `schedule` or `trigger` entry in the front matter of the task's skill (see 5.6), and each run is logged in `system/proactive-runs.md` in the same commit as its result. `python3 scripts/check.py --tasks` prints every task with its Type, Owner Role, Skill or Code, and any schedule or trigger.
* **`## Outputs`** — What exists when the process finishes.
* **`## Rules`** — The defaults and `Never` rules for this workflow.
* **`## Related`** — The linked formats, skills, scripts, and open gaps.
* **`## Process Skill`** and **`## Reporting`** — Both optional after `## Related`. `## Reporting` is required for a **Management** process, which checks that the application as a whole is working: it lives only in `process/management.md`, is completed by one skill named across its tasks, names a recipient role and a record, and each completion is logged in `system/management-checklist.md`. `python3 scripts/management-checklist.py` shows which management processes are due or completed for the current period.

### 5.4. Format Contracts (`formats/`)

A format contract is the schema for one kind of Markdown document. `formats/README.md` holds the shared rules across the entire repository (the standard header, single-record vs. multi-record heading rules, reference rules, and the table of all formats). System contracts live in `formats/system/`. Client contracts live in `formats/clients/`. Contracts for documents that live in an external system (never held in this repository) live in `formats/external/`. Each contract governs one document type and contains:
* **`# Purpose`** — Why the document exists.
* **`# Location`** — Where files of this format live.
* **`# Header`** — Any additions to the standard YAML front matter.
* **`# Body`** — A fenced Markdown template showing the exact `#`, `##`, and `###` headings in order, with instructions under each heading explaining what belongs there and how it is formatted.
* **`# Rules`** — Business and structural invariants for that document type.
* **`# Vocabularies`** — Closed tables of allowed Display Names for fields that select from a fixed list.
* **`# Checks`** — The exact rules `scripts/check.py` enforces on every file carrying `format: <name>`.

When a skill and a format disagree, the format wins. When a process asks for data a format cannot hold, you change the format first (bumping `format_version`) or the process yields.

### 5.5. Subtree Agent Files (`<directory>/AGENTS.md`)

While the root `AGENTS.md` sets the global contract, individual directories have local rules that only matter when an agent is working inside that folder. We place a focused `AGENTS.md` file inside `process/`, `formats/`, `clients/`, `system/`, `docs/`, and any shared catalog directory.

For example:
* `formats/AGENTS.md` enforces the atomic migration rule: you never change a format without bumping `format_version`, updating every active document that uses that format, and updating `scripts/check.py` in the same commit.
* `process/AGENTS.md` enforces that processes state business intent without duplicating format schemas or skill procedures, and that client-specific commercial overrides live in `clients/<slug>/client.md`, never in `process/`.
* `clients/AGENTS.md` enforces strict tenant isolation: a client folder may never link to, copy from, or compare against another client folder.
* `system/AGENTS.md` enforces the shared-data boundary: `system/` holds users and assigned-client routing, roles, external-system guidance, the backlog, the source backlog reviews log, the management checklist, the proactive runs log, the work layer (where client issues live in GitHub and the one-way issue sync for everything else; it ships `Disabled` and is enabled by a full `setup-application` run), and the question journal. An agent doing client-specific work may read users, roles, external-system guidance, and the assigned-client entries for that client only, and never writes a client business fact into `system/`.

### 5.6. Skills (`<skills-dir>/<skill-name>/SKILL.md`)

A skill is an invocable, step-by-step procedure that executes a task (or a bounded step) of a process. Instead of typing a long prompt and hoping the AI remembers your rules, the operator invokes a skill by name (`/setup-application`, `/setup-client`, `/improve-process` in Claude Code; `$setup-application`, `$setup-client`, `$improve-process` in OpenAI Codex; or `@setup-application` in Gemini).

Every skill lives in `<skills-dir>/<skill-name>/SKILL.md`, is registered in `<skills-dir>/README.md`, and opens with YAML front matter (`name`, `description`, `roles`, `summary`, an optional `group`: the stage group of the one lifecycle stage file whose processes name it as a Task Skill or Process Skill, else the role group of its one role, else none, meaning shared; and optional `schedule` and `trigger` lists, the only home of the schedules and triggers that run, propose for, or remind about the skill, each entry giving `mode`, `cadence` or `event`, `action` (`Run`, `Propose`, or `Remind`), and `owner` in the strict shape `.agents/skills/AGENTS.md` defines) followed by seven mandatory sections:
1. **`## When to use`** — The exact trigger and process task this skill serves.
2. **`## Inputs`** — What the operator must supply (and how the skill prompts if an input is missing—never guessing).
3. **`## Reads`** — The exact process, format, catalog, and data files the skill loads before acting.
4. **`## Procedure`** — Numbered, deterministic steps including explicit human review gates and `check.py` runs.
5. **`## Writes`** — Every repository file (and any interstitial `tmp/` file) the skill creates or updates.
6. **`## Stops when`** — The exact completion bar where the skill halts and reports back to the operator.
7. **`## Never`** — The actions this skill is forbidden to take.

### 5.7. Deterministic Verification Scripts (`scripts/`)

LLMs are probabilistic engines; they are terrible accountants. You never rely on an LLM's promise that it followed a format contract. You enforce the contract with deterministic Python or TypeScript programs in `scripts/`, documented in `scripts/README.md`:

* **`scripts/check.py`** lints every governed Markdown file in the repository against its format contract: YAML front matter keys and types, `format_version` alignment, exact heading hierarchy and section order, closed vocabulary values, cross-file reference integrity, task structure in `process/` and the schedule and trigger entries in skill front matter, inventory synchronization, and `--staged` commit checks verifying that `updated` and `updated_by` changed on every modified file. It reports `ERROR` and `WARN` lines and never edits a file itself.
* **`scripts/setup-scripts.py`** configures and verifies the repository's skill exposure and native context pointers for the target AI environment (`--env claude`, `--env openai`, `--env gemini`, or `--check`), ensuring every skill in `<skills-dir>/` is wired up and matches `<skills-dir>/README.md`. For the vendor the root `AGENTS.md` names, it also writes the agent permission settings (for Claude, `.claude/settings.json`) from the `## Agent Permissions` of the `Active` records in `system/external-systems.md`, with a fixed deny list for commands that print the environment or a secret; `check.py` reports drift between the two.

### 5.8. Shared Catalogs (Catalogs and Registries)

Processes, formats, skills, and scripts are the machinery of your factory. Shared Catalogs and Client Data are what run through the machinery.

**Shared Catalogs and Registries** (such as a `content-types/` library, a product catalog, or `SERVICES.md`) sit at the repository root and define the menu of reusable building blocks your business offers across all clients.

### 5.9. Client Data (`clients/<slug>/`)

**Client (or Entity) Data** gives each customer, account, or project its own isolated folder under `clients/<slug>/` whose filenames mirror the format contracts in `formats/`:

* `client.md` is the single source of truth for who the client is, including its `## Owner Role`: the role that owns the account. The account owner is the user named for that role in the optional `## Team` (one `| Role | User |` row per role, naming an Active assigned user who holds the role by email heading only), or else the one Active user assigned to the client who holds that role anywhere in their `## Roles`, and `customer-success-manager` owns each client account by default and runs its ongoing account management. The Owner Role is limited to the `Active` roles that can run both owner skills, `update-client-owner` and `update-client-engagement`, as their `roles` front matter names them. `check.py` errors on two owners with no Team row and warns on none. Its `## Engagement Status` is `Active` or `Paused`: a paused client's terms (start and resume dates, what stops and continues, the billing position, the client's stated reason, and the decision row) live in `# Pause`, which returns to `None` on resume, and an exiting client's `# Exit` records who initiated it, the stated reason from a fixed list, the contract end, the real last day of service, and the decision row before the folder is archived. Both sections are written only by `update-client-engagement` and never hold an amount or an inferred reason. `contracted-products.md` (once the client has signed an order form) is the single source of truth for what the client is owed and on what frequency, each line mapped to a product in `system/products/`, traced to its signed PDF, and recording in its Agreement column the Master Subscription Agreement release that PDF was signed under. Every order form names the Master Subscription Agreement as its governing agreement, by its current Trust Center URL or, under the Agreement Version override, a release-pinned URL. A signed order form is kept only as its PDF in `order-forms/`, stored as signed, with no Markdown copy. No other file restates those facts.
* Domain foundation documents (such as personas, topics, style guides, or requirements) hold the grounded context for that client.
* Active operational files (such as `current-plan.md`, `prior-plans/<YYYY-MM-DD>.md`, and produced deliverables) track the work moving through the tasks defined in `process/`.
* A client deliverable leaves the system only as a PDF in that client's own Google Drive folder, sent from a Gmail draft by a person. A Claude artifact is a working view, never the delivery. Month subfolders, in the repository and in Drive, are named `YYYY-MM`.
* Every Gmail draft to someone outside the organization ends with the sender's booking footer (`Book time: 15 | 30 | Hour`, linked to their own booking pages), and a draft that offers a meeting picks and states its length.
* `process-runs.md` holds `# In Flight` and `# Completed`, tracking every run of a process from `process/` for this client: the process, its current task, the responsible party (on a person task the first Owner Role or the user who took it on, otherwise `Agent`), and status notes.
* A client's issues are not a file. They live in GitHub, in the `Client Issues` project, as defined by `system/work-layer.md`: a `Gap` (a missing or conflicting fact), a `Client Issue` (a material issue the client raised), a `Client Ask` (something we need from the client, with a due date, a default, and one reminder), or a `Risk` (a warning sign that the client may leave, with one Signal from a fixed list, never shown to the client). Each is labelled with its client, kind, area, and owning role (by default the client's Owner Role), and skills reach them only through `scripts/client-issues.py`. Closing one requires writing the answer into the document its Area names in the same commit, and a significant answer becomes a `decision-log.md` row citing `issue #<n>`. The project shows every client, but work on one client lists only that client's issues. `find-next-steps` matches in-flight steps to a user's role and takes them on; `report-client-status` reports everything in flight for one client, or, in its `all` mode, one line per client built from that client alone, in name order and never ranked or compared.
* `decision-log.md` is the single, central log of every decision made for this client. It replaces any file-specific `# Decisions` section; no other document in the client folder keeps its own decisions table. Rows are append-only, and a reversal is a new dated row. Before an agent asks the operator a question during client work, it has a subagent read `decision-log.md` first: if an existing decision answers the question or gives enough confidence to decide, the agent proceeds on that decision and cites it rather than asking. Every concession offered to keep a client is its own row with Area `Contracted Products`, whether or not the client accepted it.

### 5.10. System Records (`system/`)

The `system/` directory holds records shared by the whole application: users, the clients each user is assigned, operational roles, external-system guidance, the application backlog, and the question journal. Roles are groups of people who do the same work, not job titles: fewer, well-defined roles are better, the application does not need a role for every title, and a new role is added only when no existing role can own the work. Process tasks name roles as owners and backups, and each process names a supervisor role. A user holds one or more roles, listed in priority order in `## Roles`: the first is their primary role, which leads in training, skill lists, and reporting that names one role per user, while every role they hold brings them its tasks, setup steps, duties, and skills; the order never decides who owns a task or a client issue. A user's `## Assigned Clients` in `system/users.md` may name a client slug. It does not hold that client's business facts. `system/AGENTS.md` lets client-specific work read users, roles, external-system guidance, and the assigned-client entry for the client being served, and forbids writing client facts into `system/`.

The shared records are `system/users.md`, `system/user-roles.md`, `system/external-systems.md`, `system/application-backlog.md`, `system/source-backlog-reviews.md`, `system/management-checklist.md`, and the **Question Journal** (`system/question-journal.md`). Every question an agent asks the operator beyond the questions a skill's prompt explicitly requires is appended to the journal's `# Open` table with:

* **Question** — The question exactly as it was asked.
* **Skill** — The skill that was running when the question arose, or `—` when none applied.
* **Process** — The governing process, or `—`.
* **Task** — The process task the agent was in.
* **LLM** — The model that asked the question.

When a change absorbs the question, the row moves to `# Closed` and gains a **Change** reference. It does not stay open with a status word rewritten in place.

An entry is never closed by answering the question in the session. It is closed by the process change or prompting change that makes the question unnecessary, applied through `review-question-journal` and `improve-process`. A question that recurs after it was acted on is a defect in that change and reopens the entry.

---

## 6. Starting Skills

Every repository built on this framework starts with the skills in `.agents/skills/`. Together they configure the application, bring clients onto the line, maintain the people who use it, capture later improvements, upgrade the factory as you operate it, and turn the questions agents ask you into factory upgrades.

### 6.1. `setup-application` — Configuring the Application

`setup-application` is the generic setup and configuration skill. With a request, it decides which files in `system/` must change and interviews the operator for those files. With no request, it scans `system/` and the reserved framework files, checks them against their formats, and interviews until required setup is complete. An empty repository is filled in creation order, which is a full setup from scratch.

**How `setup-application` works:**
1. **Reads the Blueprint:** Reads this governing document (`docs/build-any-ai-application.md`) and inspects the current repository state.
2. **Routes the Request:** If the operator supplied a request, names the `system/` files it changes. A mechanism change is handed to `improve-process`. User and assigned-client changes are handed to `setup-user`.
3. **Scans When No Request Is Given:** Checks root `AGENTS.md` and the `README.md` and `AGENTS.md` files for `process/`, `formats/`, `.agents/skills/`, `scripts/`, `clients/`, and `system/`, plus every governed file in `system/`. Missing framework files are created in Global Context, Process, Format, Subtree Agent, Skill, then Script order. The root `AGENTS.md` conforms to `formats/system/global-context.md`. Processes conform to `formats/system/process.md`.
4. **Interviews for External Systems:** Starts from the default stack the template ships in `system/external-systems.md`, with the records that need no shared setup (Google Calendar, Meet, Drive, and Docs eSignature, Slack, and GitHub) `Active` and the rest `Planned`—Google Workspace Business Standard (Gmail, Google Calendar, Google Meet, Google Drive, and Google Docs eSignature), Slack Pro, GitHub Team, the organization's password manager, where shared and client logins live, WordPress, and the model provider the agents run on (`claude`, Category `AI`, set `Active` only once the operator confirms the AI Usage Policy Section 10 review)—whose coordination guidance names the one default tool for each action, such as sending email through Gmail or getting signatures through Docs eSignature. The operator confirms or retires each record, names the password manager's vendor, and adds any other system, such as a CRM. Each record's `## Agent Permissions` names the agent tool and command grants it needs; when a record goes `Active`, `setup-scripts.py` adds its grants to the vendor's permission settings.
5. **Walks Shared Administration:** Walks the operator through the shared installation or administration those systems need before any individual user connects.
6. **Enables the Work Layer:** In a full run with no request, sets `system/work-layer.md` to `Enabled` with the deployment's repository and its `Client Issues` project, which client issues require. GitHub Team licenses are guaranteed, so this step is not deferred.
7. **Verifies:** Runs `python3 scripts/setup-scripts.py` and `python3 scripts/check.py`, and writes `tmp/setup-application-report.md`.

### 6.2. `improve-process` — Turning Operational Friction into Factory Upgrades

No process survives first contact with reality unchanged. As you run your application, you will spot steps where you have to edit an agent's output by hand, fields you forgot to capture, new branching outcomes, or `Manual` tasks ready for an agent. Instead of hacking files ad hoc and breaking your contracts, you run `improve-process`.

**How `improve-process` works:**
1. **Refine the Requirement:** Grills the request until the requirement and acceptance criteria are sufficient to plan. Reads the inventories across `AGENTS.md`, `process/README.md`, `formats/README.md`, `.agents/skills/README.md`, and `scripts/README.md` before asking for a fact the repository already holds.
2. **Write the Plan and Wait:** Writes an implementation plan that walks Global Context, Processes, Formats, active data, subtree agents, skills, and `scripts/check.py`. Presents the plan and waits for explicit approval before editing a governed file.
3. **Implement and Review in Parallel:** After approval, one fresh-context subagent writes a review plan from the requirement and the approved plan. At the same time, the implementing agent applies the plan in dependency order, including format version bumps and active-file migration. A final fresh-context subagent runs the review plan and fixes verified gaps. The run ends when `python3 scripts/setup-scripts.py --check` and `python3 scripts/check.py` pass.

### 6.3. `setup-client` — Onboarding Clients and Entities Without Invention

Whenever your application manages clients, customers, deals, or projects, you need a single, disciplined gateway for bringing a new entity into the repository. That gateway is `setup-client`. There is never a second, informal backdoor for creating client folders by hand.

**How `setup-client` works:**
1. **Intake:** Takes whatever the operator provides (pasted text, notes, files, or nothing), asks for the client slug, and stops if `clients/<slug>/` or `archive/<slug>/` already exists.
2. **Mechanical Scaffolding and Setup Ledger:** Creates `clients/<slug>/`, writes what the operator supplied into the format-governed documents (`client.md`, `process-runs.md`, `decision-log.md`, and any domain files your application defines) with standard YAML headers stamped with your operator email, and opens a running **Setup Ledger**. Every section written as `None`, every placeholder value, every required field the operator has not yet answered, and every `check.py` warning is added to the Setup Ledger with its `Area`, `Evidence`, and a `Recommended Approach`—never a guessed fact.
3. **Interview and Ledger Walk:** Interviews you for each blank required field and walks the Setup Ledger with you in chat, one entry at a time. When you accept a recommendation or supply an answer, the skill writes it into the target document, closes its client issue with a Resolution comment, and appends a significant decision to `decision-log.md`. When you defer an item (because only the client can answer it), the skill opens a `Gap` client issue in GitHub with a concrete `Next Step`.
4. **Verification and Report:** Runs `python3 scripts/check.py <slug>` after every write, saves the complete ledger record to `tmp/setup-report-<slug>.md` (uncommitted), and stops with a lint-clean client folder ready for commit.

### 6.4. `review-question-journal` — Turning Questions into Fewer Questions

Every row in `system/question-journal.md` is a moment where the line stopped and waited for you. `review-question-journal` works through those rows so the same stop does not happen twice. It runs at the repository level, never inside a client folder.

**How `review-question-journal` works:**
1. **Reads the Journal:** Loads every `Open` entry in `system/question-journal.md` along with the skill, process, and process task each entry names.
2. **Reviews Each Entry:** For each question, an agent asks why the process could not answer it on its own and proposes one of two remedies:
   * **Process change** — The question exposed a gap in the fixed inputs the process already holds: a missing field, vocabulary value, task, or branch. The remedy is a change to the process, format, or script so the information is in the record before the task begins.
   * **Prompting change** — The question exposed an ambiguity in the specification the operator supplied. The remedy is a change to how the skill prompts the operator upfront, so the information is collected at the start of the process rather than mid-task. This is a change to the way specification documents are authored, not to the data the process holds.
3. **Proposal Gate:** Writes the per-entry analysis and proposed remedy to `tmp/review-question-journal-proposal.md`, presents it in chat, and waits for your explicit approval before anything is changed.
4. **Hands Off to `improve-process`:** For each approved remedy, invokes `improve-process` to apply the change atomically across the affected process, format, skill, and script files.
5. **Closes by Change, Never by Answer:** Moves each absorbed entry to `# Closed` with the change that absorbed it. An entry is never closed because the question was answered in a session. If a closed question is asked again later, the new row cites the earlier entry, and the recurrence is treated as a defect in the change that was supposed to absorb it.

### 6.5. Shared Application Skills

These skills operate the shared records in `system/` and the client decision path:

* `setup-user` is the front end for setting up a person: it adds or edits them, records their roles and assigned clients in `system/users.md`, offers each assigned client's `## Team` row, and has the operator validate that the external accounts the person needs exist in every listed system. `remove-user` is its complement: it retires the person (the record is never deleted), clears their assigned clients and their client `## Team` rows, hands over owned external systems and in-flight work, and has the operator confirm each external account is removed.
* `setup-my-account` checks one user's own account and fixes only what is missing, so it can be run at any time: their connections, the `## User Setup` steps in `system/external-systems.md` their roles need (recording Google Calendar booking links of 15, 30, and 60 minutes in `system/users.md` `## Booking Links`), and a scheduled task in the agent environment for every `schedule` entry in skill front matter owned by a role they hold (or `All users`): a `Run` that completes and commits an `Agent Scheduled` task, a `Propose` that leaves a branch, or a `Remind` such as each Management process's monthly reminder. A scheduled run never asks a question and never skips a client for lack of input; it completes and commits, or fails loudly to the task owner. It does not repeat the shared administration `setup-application` already completed, and it does not store secrets.
* `train-me` teaches one user the application scope, their recorded roles (primary first), and only the actions they take and the decisions they make; format concepts, scripts, and verification are taught only to the System Administrator. `train-me practice [role]` lets a learner run their role's skills on the fictional practice clients in `clients/practice-*/`, with the agent playing the client from those records and labelling each reply simulated; the sequence is derived at request time, practice issues stay in a local store and never reach GitHub, and `train-me practice reset` (`scripts/reset-practice-clients.py`) restores them. `setup-application` and `improve-process` keep the practice clients current as processes are added.
* `add-to-backlog` interviews the operator until the request is fully specified, then records it as a later application change with a typed request. `process-backlog` triages the whole backlog with the operator, then plans, implements through `improve-process`, reviews, closes, and commits each accepted item in turn.
* `review-source-backlog` asks for the path or GitHub URL of another application's backlog, gives each of its rows a verdict (Adopt, Not Applicable, Already Covered, or Defer), hands each adopted item to `add-to-backlog`, and logs every verdict in `system/source-backlog-reviews.md` so a later run offers only new, changed, or deferred rows. Run in the template, an adopted item reaches every application through `upgrade-app` once it is implemented.
* `review-open-issues` logs a client's material issues, asks, and risk signals as GitHub client issues (its `log` mode), and walks one client's open client issues, writing each accepted answer and the decision log together (its `review` mode).
* `find-next-steps` reads a user's roles and assigned clients, lists the in-flight process steps whose current task a role they hold owns or backs up (the primary role's first), assigns the ones the user takes on, and walks each to its graduation criteria.
* `update-client-owner` is run by a client's incoming account owner and forces the whole handover in seven steps that each must graduate: one owner assigned, the outgoing owner's in-flight rows taken over, a handover brief in `tmp/`, every open client issue given a Next Step, a client notice drafted in Gmail and never sent, external access confirmed, and an optional Owner Role change. A re-run resumes from its step ledger.
* `update-client-engagement` puts pauses and exits on the record: `pause` writes the terms into `client.md` `# Pause` with a decision row and a forced decision at the resume date, `resume` resumes, extends, or exits, and `exit` records who initiated it, the client's stated reason from a fixed list, and the real last day of service, then completes in-flight runs, closes open client issues, and archives the folder. Every save concession is a decision row, and every notice is a Gmail draft.
* `report-client-status` reports everything in flight, open, waiting on the client, and recently completed for one client from its `process-runs.md` and its client issues, with a Renewal Notices part that flags contracted lines near their notice deadline or ending, never with an amount, and a Risk signals part that is never exported; its `all` mode gives one line per client the user may serve, never ranked or compared, with counts of existing records.
* `upgrade-app` compares this repository with the template at `https://github.com/1-to-100/ai-native-app`, writes a step-by-step upgrade plan under `docs/upgrades/`, and reviews the result in a fresh context.

---

## 7. Repository Layout

### 7.1. Canonical Directory Map

Every repository built from this base template uses the same top-level layout so both people and agents always know where every rule, process, schema, skill, script, and record lives:

```text
AGENTS.md                   Global Context: application scope, target AI environment, and universal rules
README.md                   Operator quick-start guide, starting skill commands, and repository map
.gitignore                  Excludes OS noise and all files inside tmp/ (keeping tmp/.gitkeep)
docs/                       General repository documentation not covered elsewhere
  README.md                 Inventory of docs/
  AGENTS.md                 Rules for docs/
  build-any-ai-application.md  This master governing blueprint
process/                    Lifecycle stage files holding the business processes (for example sales.md, delivery.md)
  README.md                 Inventory of lifecycle stages and processes, and how task ownership and Types work
  AGENTS.md                 Rules for writing and versioning lifecycle stage files
formats/                    Format contracts (schemas) for every governed Markdown document
  README.md                 Shared header, body, reference, and naming conventions + format inventory
  AGENTS.md                 Rules for changing formats and bumping format_version atomically
  system/                   Contracts for root context, processes, and system/ records
  clients/                  Contracts for client records
  external/                 Contracts for documents that live in an external system, such as the order form drafted for signature, which names the Master Subscription Agreement as governing
clients/                    One isolated subfolder per client or entity (clients/<slug>/)
  README.md                 How client folders are structured and operated
  AGENTS.md                 Tenant isolation and client-folder rules
  <slug>/                   client.md, process-runs.md, decision-log.md, and contracted-products.md with order-forms/ (signed PDFs) once signed; client issues live in GitHub
system/                     Application-wide shared records
  README.md                 Inventory of system records
  AGENTS.md                 Shared-data boundary and append-only rules for system/
  users.md                  People who use the application, by email, with their roles (primary first) and assigned clients
  user-roles.md             Operational roles (kept few), with the processes and tasks of each role
  external-systems.md       External systems and how agents should coordinate with them
  products/                 The optional product catalog, one file per product (retired products move to archive/products/); client-facing fields are published as Trust Center product terms
  organization.md           The operating organization's identity: legal name, entity type, domain, notice addresses (the legal documents' placeholders)
  legal/                    The standard legal document set (Master Subscription Agreement, its policies, and a guide), with a status registry in README.md and the Trust Center publications log (releases and product pages) in publications.md
  application-backlog.md    Application changes held for later implementation
  source-backlog-reviews.md Reviews of another application's backlog and the verdict on each row
  management-checklist.md   Log of completed management reviews
  work-layer.md             What lives in repository files vs GitHub; client issues and the Client Issues project; the sync switch (ships Disabled, enabled by setup-application)
  question-journal.md       Questions asked beyond what a skill requires, and the change that absorbed each one
archive/                    Retired client folders and retired catalog items (nothing is ever deleted)
  README.md                 Rules and inventory for archived records
.agents/skills/             Source of truth for procedural agent skills
  README.md                 Inventory of all skills (inputs, reads, writes, stopping points)
  setup-application/        Skill: configure the application, or set it up from scratch when files are missing
  improve-process/          Skill: refine, plan, implement, and independently review a mechanism change
  setup-client/             Skill: onboard a client from whatever the operator provides, interviewing for the rest
  process-meeting-notes/    Skill: after any external call, draft the follow-up in Gmail and route its decisions and asks
  review-open-issues/       Skill: resolve one client's open issues into the decision log
  find-next-steps/               Skill: find and take on the in-flight process steps that match a user's roles
  report-client-status/            Skill: report everything in flight and open for one client, including Renewal Notices (no amounts), and optionally export a client-facing PDF to the client's Drive Reports/YYYY-MM/
  report-product-catalog/          Skill: render the product catalog as one private, browsable internal Claude artifact at a stable URL
  update-contracted-products/ Skill: record a signed order form PDF in the client's contracted products and open a newly bought product's onboarding runs, or in `notice` mode draft an unsent renewal notice for one line, with no amount
  setup-user/               Skill: add or edit a user, their assigned clients, and validate their external accounts
  remove-user/              Skill: remove a user fully, including their external accounts
  update-client-owner/      Skill: hand a client account to its new account owner, end to end
  update-client-engagement/ Skill: pause, resume, or exit a client on the record
  setup-my-account/         Skill: set up or check one user's own account, booking links, and scheduled duties
  train-me/                 Skill: teach a user what their roles do, and let them practise on fictional practice clients
  add-to-backlog/           Skill: capture a later application change
  process-backlog/          Skill: triage the backlog, then work each accepted item to a commit
  review-question-journal/  Skill: turn journaled questions into process or prompting changes
  review-source-backlog/    Skill: review another application's backlog and adopt useful items
  upgrade-app/              Skill: bring this repository up to the current template paradigm
  setup-order-form/         Skill: draft a client's order form under the published Master Subscription Agreement, export it to Drive for Google eSignature, and track the signature
  update-legal-documents/   Skill: set the organization's details, change or approve the standard legal documents, and publish them and the product terms pages to the Trust Center
scripts/                    Deterministic verification and environment setup programs
  README.md                 Inventory of scripts and when to run them
  AGENTS.md                 Rules for scripts/
  check.py                  Format, process, header, reference, and staged-diff linter
  setup-scripts.py          Configures and checks skill exposure and agent permission settings for Claude, OpenAI, or Gemini
  sync-github.py            One-way sync of process runs and backlog rows to GitHub issues (run by .github/workflows/sync-github.yml)
  client-issues.py          The only way skills open, list, update, close, and remind on client issues in GitHub
  publish-trust-center.py   Publishes the approved legal documents as a numbered Trust Center release, and the product terms pages, on the organization's WordPress site
  reset-practice-clients.py Restores the fictional practice clients (clients/practice-*) and their local issue store
  practice-issues/          Issue seeds for the practice clients' local store (never GitHub)
  tests/                    Regression tests for the scripts; not an inventoried script
tmp/                        Git-ignored working directory for interstitial agent files, drafts, and reports
  .gitkeep                  Keeps the empty tmp/ directory present in every clone
```

* **`docs/`** holds general documentation for the repository that does not belong inside a specific process, format, or client folder. In every default repository, `docs/build-any-ai-application.md` lives here so `setup-application`, `improve-process`, and human operators always have the governing factory blueprint inside the checkout. `docs/upgrades/` holds the step-by-step plan produced by `upgrade-app`.
* **`tmp/`** sits off the root of the repository with all files inside it ignored by Git (`tmp/*` in `.gitignore`, preserving only `tmp/.gitkeep`). Agents use `tmp/` to store interstitial working files—setup reports (`tmp/setup-report-<slug>.md`), change proposals (`tmp/improve-process-proposal.md`, `tmp/review-question-journal-proposal.md`), setup summaries (`tmp/setup-application-report.md`), and slide deck sources—so working scratchpads never pollute the permanent record or get committed by accident.

### 7.2. Vendor-Optimized Configurations

When `setup-application` runs `python3 scripts/setup-scripts.py --env <vendor>`, the repository tailors its skill and context wiring to the chosen AI environment. The `<skills-dir>/` placeholder used throughout this document resolves to the **Skill Discovery Location** for the row matching the `# Target AI Environment` in the root `AGENTS.md`:

| Target AI Environment | Root Context File | Skill Discovery Location (`<skills-dir>/`) | How Operator Invokes a Skill | Native Environment Optimizations |
| --- | --- | --- | --- | --- |
| **Claude** (`claude`) | `AGENTS.md` (read natively by Claude Code) | `.claude/skills/<name>` symlinked to `../../.agents/skills/<name>` | `/<skill-name>` (e.g., `/setup-application`) | Uses Claude Artifacts for interactive review decks and client approval drafts; uses subagents for isolated research and fresh-context review. |
| **OpenAI** (`openai`) | `AGENTS.md` (read natively by Codex) | `.agents/skills/<name>/SKILL.md` (native location) | `$<skill-name>` or `@<skill-name>` (e.g., `$setup-application`) | Uses Codex terminal execution and sandboxed worktrees for automated verification loops. |
| **Gemini** (`gemini`) | `AGENTS.md` plus `GEMINI.md` symlinked to `AGENTS.md` | `.agents/skills/<name>/SKILL.md` and `.gemini/skills/<name>` symlinks | `@<skill-name>` or `/<skill-name>` | Pairs `GEMINI.md` context loading with Gemini CLI commands and Google Workspace handoff flows. |

### 7.3. The Inventory and Subtree Contract Rule

Every major directory in the repository (`docs/`, `process/`, `formats/`, `clients/`, `system/`, `<skills-dir>/`, `scripts/`) follows a strict two-file pairing rule:
1. **`README.md` is the inventory.** It lists every file or skill in that directory in a structured table, explaining when to use it and what it governs. Whenever a skill or operator adds, renames, or retires a file in that folder, the folder's `README.md` must be updated in the same commit, and `scripts/check.py` verifies that the inventory and the disk agree.
2. **`AGENTS.md` is the local contract.** It states the rules an agent must follow when creating or editing files inside that directory.

That is the entire line. Pick your AI environment, run `setup-application` to configure the repository, bring clients in through `setup-client`, run `improve-process` every time you see friction, and run `review-question-journal` every time an agent had to stop and ask you something. Stop building by hand.
