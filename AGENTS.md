# Coffee House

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

## Deployment handoff

- The repository-root `deploy.yaml` is the release prompt for Codex running on the server. It is separate from the development `compose.yaml`. Do not execute it as a shell script, CI workflow or infrastructure manifest.
- Always write and maintain `deploy.yaml` entirely in English, including comments, release notes, instructions, checks and rollback steps. Write deployment reports in English too, regardless of the conversation language.
- When preparing a release, review the actual Git range and migration files. Update the base, full application commit, ordered change list, migrations, build steps, verification and recovery instructions together. Keep credentials, private data and server-specific secrets out of the file.
- Pin the last application commit before committing the handoff so the file never needs to reference its own commit hash. Parse the YAML, verify the release metadata against Git and check the diff before pushing. If application changes follow the pin, refresh the handoff before deploying them.
- On the server, read the full handoff and use its release metadata and prompt together. Deploy only on an explicit deployment request. A request to prepare or review the handoff does not authorize server changes. Preserve the existing production setup and user data. Report blockers and verification results accurately.

## Git workflow

- After verifying completed project changes, commit and push them to GitHub unless the user directs otherwise.

## Codex conversation and UI skills

- Use the concise response style from `$caveman` by default in Codex conversations. Keep the user's language and preserve exact paths, commands, results, and errors. If the user asks for normal mode, follow that preference for the rest of the conversation.
- Use `$find-skills` when the user asks to discover or install a skill.
- Use `$anti-ui-slop` when designing, implementing, or refining a user interface. Work from the project's existing UI and design conventions. The bundled playbooks work without a UIZZE account.
- Use `$web-design-guidelines` when reviewing web UI changes for usability and accessibility. Review the affected files and follow the project's verification instructions.

Skill sources are [Caveman](https://github.com/JuliusBrussee/caveman/tree/c1b12c1771c2314a7f2ea0ec7d503f50e323f6c4/skills/caveman), [Find Skills](https://github.com/vercel-labs/skills/tree/fc1cc73bceaeba2ffa1d1d8f8a0096663f504c6b/skills/find-skills), [Anti UI Slop](https://github.com/github/awesome-copilot/tree/8d5f0a6ce22af2bf95525d1a547fc59793f5cf9e/skills/anti-ui-slop), and [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937).
