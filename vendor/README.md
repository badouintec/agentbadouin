# Vendored Earthaccess Installer

This directory contains a pinned copy of the Earthaccess inference installer:

- `earthaccess-config.sh`
- `onboarding_config.py`
- `VERSION` — source commit from `earth-skills/inference`

The installer contains no credentials and never sends the inference key to the
repository.

To update it, copy the current files from the inference repository and update
`VERSION`:

```bash
cp ../../../earth-skills/inference/scripts/configure.sh earthaccess-config.sh
cp ../../../earth-skills/inference/scripts/onboarding_config.py onboarding_config.py
git -C ../../../earth-skills/inference rev-parse HEAD > VERSION
```
