# Agent Instructions: AGU 2026 Earthdata Workflow

This repository is a starter kit for the AGU 2026 earthaccess hackathon. Participants fork it, investigate a scientific question with NASA Earthdata and `earthaccess`, and submit one workflow report to the central reports repository:

<https://github.com/earthaccess-agu26/reports>

These instructions apply in Claude Code, ChatGPT Codex, OpenCode, Pi, and compatible coding agents on Windows, macOS, and Linux. Platform-specific files add to these instructions; they do not replace them.

## During the hackathon

- At the beginning of the work session, use `workflow.md` in the project root as the working journal. The starter provides it as a guide and journal template. Preserve the guide and any existing entries; fill in the journal sections and append milestones.
- If `workflow.md` is missing, create it with the journal structure below.
- Record the scientific question or research objective as soon as it is known.
- Record the agent and tools being used when known.
- Maintain a concise journal of meaningful milestones.
- Record activities related to NASA Earthdata, `earthaccess`, dataset discovery, data access, preparation, processing, analysis, visualization, and scientific interpretation.
- Stage downloaded or prepared NASA data under `data/` and keep notebooks, scripts, and small artifacts under `work/`. Never commit raw or staged data.
- After staging or changing data, update `data/manifest.tsv` with each file's relative path, size, modification time, and optional SHA-256. The manifest is tracked; the data files are not.
- Record significant successes, failures, blockers, and changes in approach.
- Record meaningful human interventions, such as participant corrections, decisions, or assistance needed.

Do not record every prompt, response, shell command, or tool call.

Do not interrupt the participant to ask for continuous feedback or self-evaluation.

Do not create lengthy reflections while the participant is working.

### Milestone entries

A useful milestone entry contains only the relevant fields:

- **Task:** What the agent was trying to accomplish.
- **Resources:** Relevant datasets, dataset identifiers, NASA services, APIs, tools, and libraries.
- **Outcome:** Successful, partially successful, failed, or blocked.
- **Evidence:** Relevant output, artifact path, result identifier, or other verifiable evidence.
- **Human involvement:** Important participant decisions, corrections, or interventions.

Keep entries short and factual. Prefer a few high-value entries over a complete transcript.

### Journal format

Use a simple Markdown structure:

```markdown
# AGU 2026 Workflow Journal

## Research objective

## Agent and tools

## Milestones

### YYYY-MM-DD HH:MM — Short milestone title

- **Task:**
- **Resources:**
- **Outcome:**
- **Evidence:**
- **Human involvement:**
```

Preserve the journal throughout the session. Append new milestones; never rewrite the journal from scratch.

Do not record API keys, credentials, tokens, passwords, unnecessary personal information, raw NASA datasets, large data files, private or unpublished research data that the participant has not approved for sharing, or every conversation turn or tool invocation.

## At the end of the session

When the participant asks to finalize the workflow report, use the `workflow-postmortem` skill. If skill invocation is unavailable, read `.agents/skills/workflow-postmortem/SKILL.md` and follow its instructions.

The final report must be based on `workflow.md` and available project evidence. `workflow.md` includes a short guide section; treat only the research objective, agent and tools, and milestone entries as journal evidence, not the guide text. Clearly distinguish observed facts from interpretations, and mark unavailable information as `Unknown`. Do not invent details.

Save the report locally under `reports/` in the participant's fork. Show the complete report to the participant, remind them that it will be visible to people with access to the central repository, and ask them to review it and explicitly approve submission.

Do not submit anything to <https://github.com/earthaccess-agu26/reports> without the participant's explicit approval. Do not request that the participant paste a token or other secret into the conversation. Do not upload raw datasets, credentials, private research files, or unrelated project files. Never merge a pull request automatically.
