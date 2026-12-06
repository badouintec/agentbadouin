# Central Reports Repository

All participant reports are collected in:

<https://github.com/earthaccess-agu26/reports>

This is a separate repository from the starter kit. Participants' scientific projects remain in their own forks; only the approved Markdown report is submitted here.

## Expected layout

Keep the central repository simple and predictable: one Markdown report per participant at the repository root.

```text
reports/
├── README.md
├── 2026-12-05-exampleuser.md
├── 2026-12-06-anotheruser.md
└── ...
```

Filename convention:

```text
YYYY-MM-DD-<github-username>.md
```

- Use the participant's GitHub username, not an email address.
- Use the report finalization date.
- Do not create a subdirectory per participant or add elaborate metadata files.
- Do not overwrite an existing report. If a filename already exists, the participant must choose a different identifier or filename.

## Submission contract

The `workflow-postmortem` skill submits reports as follows:

1. The participant reviews the complete report and explicitly approves submission.
2. The agent verifies `gh` authentication and access to `earthaccess-agu26/reports`.
3. The agent works in a separate temporary clone so the participant's project and fork are not disturbed.
4. The agent creates a branch named `reports/<github-username>`, or a unique alternative if that branch already exists.
5. The agent adds only the approved report at the repository root.
6. The agent commits, pushes the branch, and opens a pull request against the default branch.
7. The agent shows the participant the pull request URL.
8. Nobody merges the pull request automatically.

The central repository must have a default branch and at least one commit before pull requests can be opened. If it is empty, organizers should initialize it first. If access or authentication fails, the agent explains the problem and provides the report file for manual submission.

## Privacy and content rules

Reports are visible to people with access to the central repository. Participants must have the opportunity to review and redact sensitive details before approving submission.

Never submit:

- API keys, credentials, tokens, or passwords.
- Raw NASA datasets or large data files.
- Private or unpublished research data that the participant has not approved for sharing.
- Unrelated project files.
- A report the participant has not explicitly approved.

Only the approved Markdown report belongs in the pull request.
