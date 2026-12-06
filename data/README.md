# Data directory

Put downloaded or staged NASA Earthdata files here. The raw files are intentionally ignored by Git.

Tracked in this directory:

- `README.md` — this file
- `manifest.tsv` — metadata about staged files

Keep `data/manifest.tsv` up to date so the workflow report can cite what was staged. After downloading or staging files, add one row per file:

```text
relative_path	size_bytes	modified_utc	sha256
example/granule.nc	123456	2026-12-05T18:30:00Z	optional
```

Use relative paths only. Do not include absolute paths, credentials, signed URLs, or private filenames. The SHA-256 is optional. Do not commit the raw data itself; `.gitignore` keeps everything out of Git except this README, the manifest, and the ignore file.
