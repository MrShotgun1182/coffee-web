# Coffee House deployment policy

## Development sessions

For every completed task that changes this repository, including documentation or configuration, update the root deploy.md before pushing. Use English throughout. Do not update it for read-only work, server reports or a commit that only refreshes the handoff.

1. Verify and commit the work locally. Review the actual Git range, migrations, runtime settings, dependencies and static changes. Keep the existing baseline until a successful server report confirms a newer application revision. Never infer deployment from a push.
2. Run `python .codex/refresh_deploy.py` from the root. This refreshes the generated section from committed history. Summarize the task's impact and update the manual build, configuration, migration, verification and recovery steps in deploy.md. For documentation-only work state whether any runtime action is needed. Retain all instructions needed for outstanding releases.
3. Run `python .codex/refresh_deploy.py --check` and `git diff --check`. Commit deploy.md separately and push both commits together. Repeat if more changes land. Do not create a recursive handoff for that final commit.

## Server sessions

Only an explicit request to update the server authorizes a deployment. Follow the root deploy.md. The first update action is `git pull --ff-only origin main` from the clean main release checkout. Re-read the pulled instructions before continuing. Always write the local deployment-status.md from the English template, including on failure, a blocked pull, a no-op or rollback. Never commit server output, push from production or refresh the development handoff during server operations. If the checkout cannot be written, save the report in the protected operations directory and tell the operator its path.
