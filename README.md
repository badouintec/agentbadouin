# AGU 2026 Earthdata Workflow Starter

This starter repository helps you investigate a scientific question with NASA Earthdata and [`earthaccess`](https://earthaccess.readthedocs.io/), while a coding agent keeps a light record of the work. At the end, you submit one concise workflow report to the shared collection repository:

**<https://github.com/earthaccess-agu26/reports>**

Your scientific work stays in your own fork. Only the approved Markdown report goes to the central repository.

## Before the hackathon

1. Open this repository on GitHub.
2. Fork it to your own GitHub account.
3. Clone your fork to your computer.
4. Open the cloned project directory in Claude Code, ChatGPT Codex, OpenCode, or Pi.
5. Start working on your scientific question.

You do not need to prepare a journal or configure anything else.

### Platform notes

- **Claude Code:** reads `CLAUDE.md`, which imports the shared instructions in `AGENTS.md`, and discovers the skill in `.claude/skills/`. Use your installed version's skill mechanism.
- **ChatGPT Codex:** reads `AGENTS.md` and can follow `.agents/skills/workflow-postmortem/SKILL.md` directly.
- **OpenCode:** reads `AGENTS.md` and discovers `.agents/skills/`. Mention `@workflow-postmortem` in a prompt to load it.
- **Pi:** reads `AGENTS.md` and discovers `.agents/skills/`. Use `/skill:workflow-postmortem` when skill commands are enabled.

The agents share the same instructions, so the workflow is the same in all four. Skill invocation differs by agent and installed version. If the skill cannot be invoked directly, ask the agent:

> Finalize the AGU workflow report and prepare it for submission to the earthaccess-agu26/reports repository.

That fallback works everywhere because it points the agent at the workflow in `AGENTS.md` and `.agents/skills/workflow-postmortem/SKILL.md`. The helper scripts are plain Python and work on Windows, macOS, and Linux; use `python` or `python3` depending on your installation. Final submission uses `gh` and `git`, which work in PowerShell on Windows and in POSIX shells on macOS and Linux.

## During the hackathon

- Work normally on your scientific question.
- The agent maintains `workflow.md` in the project root as part of the normal interaction, recording only meaningful milestones.
- You do not need to write a diary or continuously evaluate the agent.
- Focus on the science: data discovery, access, preparation, processing, analysis, visualization, and interpretation.

The journal is there to help reconstruct what happened. It is not a transcript, and you will not be asked for constant feedback.

## At the end

1. Ask the agent to finalize the workflow report.
2. Review the report for accuracy and privacy.
3. Complete the participant assessment questions at the end of the report.
4. Explicitly approve submission.
5. The agent creates a pull request to `earthaccess-agu26/reports`.
6. Share the pull request URL with the organizers if you wish.

The report will be visible to people with access to the central repository. Remove or redact anything you do not want to share before approving. The agent must not submit without your explicit approval, and it must not merge the pull request automatically.

Submission uses the GitHub CLI (`gh`). If it is not installed, not signed in, or your account lacks access to the central repository, the agent will explain the issue and give you the report file for manual submission.

## What is in this repository

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Shared instructions for Claude Code, Codex, OpenCode, and Pi |
| `CLAUDE.md` | Imports the shared instructions for Claude Code |
| `.agents/skills/workflow-postmortem/SKILL.md` | Canonical report-finalization skill |
| `.claude/skills/workflow-postmortem/SKILL.md` | Identical copy for Claude Code |
| `docs/reports-repository.md` | Expected layout and submission contract for the central repository |
| `.gitattributes` | Keeps Markdown and Python line endings consistent across Windows and POSIX |
| `scripts/sync_skills.py` | Synchronizes or checks the two skill copies |
| `scripts/validate.py` | Lightweight, dependency-free validation |

`workflow.md` and `reports/` are created during the session. They are not included in the starter repository.
