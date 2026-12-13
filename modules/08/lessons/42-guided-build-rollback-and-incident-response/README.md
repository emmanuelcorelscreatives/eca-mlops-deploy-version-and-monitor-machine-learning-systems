# 42. Guided build: Rollback and incident response

[Course index](../../../../README.md)

## Learning objective

Simulate a bad candidate rollout and restore the known-good service with verification evidence.

## Materials

- [setup.sh](resources/01-setup.sh) — Creates a self-contained local rollback simulation, its verification scripts, and its evidence directory. Save the content as setup.sh and run it from an empty working directory.
- [Run sequence](resources/02-Run-sequence.txt) — Commands to execute after setup, in order. The candidate verifier is expected to exit with status 1 when its prediction check fails; inspect its saved record before continuing.
- [Docker command references](resources/03-Docker-command-references.txt) — Primary-source grounding for the Compose actions used in the lab.

## Check your understanding

You have a documented recovery path and post-rollback check results.

## Next lesson

Next, test whether the restored service really meets its checks.
