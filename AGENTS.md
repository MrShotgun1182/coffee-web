# Coffee Web

## Project setup

- Follow the stack and commands documented in the repository as they are introduced.
- When adding the first runnable application or changing its commands, update `README.MD` with the prerequisites and the relevant setup, development, and verification commands.
- Keep secrets out of version control. Use placeholder values in any example configuration.

## Verification
- Verify interface changes at mobile, tablet, and desktop widths.

- Run the checks relevant to the change when the repository provides them.
- Report which checks ran and any checks that could not run.

## OpenSpec

- Use the project OpenSpec skills for spec-driven changes. Use `documents/srs.md` as the project's requirements reference.
- Run the pinned CLI with `npx --yes @fission-ai/openspec@2.3.0`.

## Graphify

- Use the Graphify skill to build a local knowledge graph when requested. Use the existing graph for architecture and relationship questions when it is available.
- Run Graphify CLI commands with `uvx --from graphifyy==0.9.126 graphify`. For the full skill workflow, make the pinned CLI available on PATH with `uv tool install graphifyy==0.9.126`.

## Git workflow

- After verifying completed project changes, commit and push them to GitHub unless the user directs otherwise.
