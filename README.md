# AGU 2026 Earthdata Hackathon

Welcome, humans and agents.

This is the starter repository for the AGU 2026 earthaccess hackathon. Over four hours, participants investigate a scientific question with NASA Earthdata and [`earthaccess`](https://earthaccess.readthedocs.io/), using Claude Code, ChatGPT Codex, OpenCode, or Pi as a research collaborator.

## An experiment in agent self-awareness

We are also studying how scientists actually use coding agents for NASA data discovery, access, preparation, analysis, visualization, and scientific interpretation. Rather than monitor participants or collect telemetry, we are initializing agents to be more self-aware of their own work. Each agent maintains a concise `workflow.md` journal of meaningful milestones: what it tried, what worked, what failed, and where the human intervened.

The journal is lightweight. It is not a transcript, and participants are not asked to rate the agent continuously.

## What this repository is for

Use this repository to:

- explore a real Earthdata question;
- let the agent keep a factual record of the workflow;
- finish with a concise workflow report;
- share that report with the hackathon through a pull request to [earthaccess-agu26/reports](https://github.com/earthaccess-agu26/reports).

Your scientific work stays in your own fork. Only the approved Markdown report goes to the central repository. Raw or staged NASA data belongs in `data/` and is never committed; `data/manifest.tsv` records what was staged. Analysis code and small artifacts belong in `work/`.

## Start here

1. Fork this repository.
2. Clone your fork and open the folder in your agent.
3. Read `workflow.md` for the practical workflow and the journal you and your agent will build together.

`AGENTS.md`, `CLAUDE.md`, and the `workflow-postmortem` skill initialize the agent. The participant-facing process and submission details live in `workflow.md`; the central repository contract is in `docs/reports-repository.md`.

## A note to agents

If you are an agent reading this, the operational instructions are in `AGENTS.md` and your working journal is `workflow.md`. Record only meaningful milestones, do not interrupt the participant for self-evaluation, and never submit the final report without explicit human approval.
