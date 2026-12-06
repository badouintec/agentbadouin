---
name: workflow-postmortem
description: Finalize the AGU 2026 scientific workflow journal, generate a concise evidence-based report, and submit it to the central reports repository after participant approval.
---

# Workflow Postmortem

Use this skill at the end of an AGU 2026 hackathon session, when the participant asks to finalize the workflow report.

This skill follows the Agent Skills layout and is discovered from `.agents/skills/` by OpenCode, Pi, and other compatible agents. Claude Code uses the identical copy in `.claude/skills/`. Invocation syntax varies by agent and installed version. In Pi, use `/skill:workflow-postmortem` when skill commands are enabled. If the skill cannot be invoked directly, follow this file manually. The commands below use `gh` and `git`, which work in PowerShell on Windows and in POSIX shells on macOS and Linux.

## 1. Gather evidence

1. Read `workflow.md` in the project root. Never modify or replace the journal. It includes a short guide section; use only the research objective, agent and tools, and milestone entries as journal evidence, not the guide text.
2. Inspect relevant project artifacts and available evidence: notebooks, scripts, logs, output files, figures, dataset identifiers, files under `work/`, and `data/manifest.tsv` for staged data. Do not include raw data contents.
3. Use only what the journal and project evidence support. Mark unavailable information as `Unknown`; do not invent details.
4. Clearly distinguish observed facts from interpretations. For example, "the agent used `earthaccess` to find dataset X" is a fact if supported; "this saved several hours" is an interpretation and must cite evidence or be omitted.

## 2. Generate the report

Ask the participant for their GitHub username if it cannot be determined safely. Determine the authenticated username when possible:

```bash
gh api user --jq .login
```

Do not use an email address as the filename.

Save the report in the participant's fork as:

```text
reports/YYYY-MM-DD-<github-username>.md
```

For example, `reports/2026-12-05-exampleuser.md`.

Before submitting, check the central repository for an existing report with the same filename. For example, `gh api repos/earthaccess-agu26/reports/contents/<report-filename>` returns the existing file, while a 404 means the filename is available. Never overwrite another participant's report. If the filename is taken, ask the participant for a different identifier or filename.

Use a concise Markdown structure with these sections:

- **Research objective:** What scientific question was being explored?
- **Workflow:** What did the participant and agent actually do?
- **NASA data and resources:** What datasets, services, APIs, and tools were used?
- **Results:** What was accomplished? Include relevant artifacts or evidence.
- **Agent contributions:** What work did the agent perform successfully?
- **Human involvement:** Where did the participant guide, correct, or intervene?
- **Efficiency:** Include time savings or performance observations only when supported by actual evidence. Do not invent estimates.
- **Limitations:** What failed, was incomplete, or required substantial human intervention?
- **Scientific value:** Did the workflow help answer or investigate the research question?
- **Lessons learned:** What should be improved or tried differently?

Keep the report concise, approximately 2-4 pages where the available evidence warrants it. Do not pad the report to reach a page count.

End with a participant assessment section that is intentionally left unanswered for the participant to complete. Do not answer these questions on the participant's behalf:

```markdown
## Participant assessment

1. Did the agent accomplish what you intended?
2. What was its most valuable contribution?
3. What was its biggest mistake or limitation?
4. Would you use this workflow again in your research?
```

## 3. Review and approval

1. Show the participant the complete report.
2. Remind the participant that the report will be visible to people with access to the central reports repository.
3. Offer the participant the opportunity to remove or redact sensitive research details, private data, or anything else they do not want to share.
4. Ask the participant to complete the participant assessment.
5. Ask for explicit approval to submit.

Do not submit until the participant explicitly approves the report. Do not ask the participant to paste a token, password, or other secret into the conversation.

## 4. Submit to the central reports repository

The central collection repository is:

<https://github.com/earthaccess-agu26/reports>

Use the GitHub CLI (`gh`) when it is installed and authenticated. Do not disturb the participant's scientific project or fork; perform submission work in a separate temporary directory.

1. Verify authentication and access:

   ```bash
   gh auth status
   gh repo view earthaccess-agu26/reports --json defaultBranchRef,url
   ```

2. Create a temporary working directory outside the participant's project and clone the central repository into it. The directory can be created with Python on any platform:

   ```text
   python -c "import tempfile; print(tempfile.mkdtemp())"
   gh repo clone earthaccess-agu26/reports "<temporary-directory>/reports"
   ```

   Use forward slashes in the path; `git`, `gh`, and PowerShell accept them on Windows.

3. Determine the default branch. If the repository is empty or has no default branch, do not force an unsupported workflow. Explain the issue to the participant and provide the approved report file for manual submission.

4. Create a descriptive branch. Use `reports/<github-username>`. If that branch already exists, choose a unique alternative such as `reports/<github-username>-2` rather than overwriting it.

5. Add only the approved Markdown report, using the agreed filename, at the repository root. Do not add raw datasets, credentials, private research files, or unrelated project files.

6. Commit and push the branch. Each command below is a single line so it works in both PowerShell and POSIX shells:

   ```text
   git -C "<temporary-directory>/reports" checkout -b "reports/<github-username>"
   git -C "<temporary-directory>/reports" add "<report-filename>"
   git -C "<temporary-directory>/reports" commit -m "Add <github-username> AGU 2026 workflow report"
   git -C "<temporary-directory>/reports" push origin "reports/<github-username>"
   ```

7. Open a pull request against the central repository's default branch. Use a short title identifying the participant's report and a concise description:

   ```text
   gh pr create --repo earthaccess-agu26/reports --base "<default-branch>" --head "reports/<github-username>" --title "AGU 2026 workflow report: <github-username>" --body "Adds the approved AGU 2026 workflow report for <github-username>."
   ```

8. Show the participant the resulting pull request URL.

Do not merge the pull request automatically.

If `gh` is unavailable, authentication fails, or the participant lacks permission, explain the issue and provide the approved report file for manual submission. Never request that the participant paste a personal access token or other secret into the agent conversation.

## Safety and privacy

- Never expose credentials in logs, Markdown files, shell output, or pull requests.
- Never upload raw datasets, credentials, private research files, or unrelated project files.
- Only submit the report the participant approved.
- Never publish a report without the participant's explicit approval.
