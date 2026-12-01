Dependabot bumps the Biome pre-commit hook (`rev` and `additional_dependencies`) but never `biome.json`, so a pinned `$schema` broke every Biome bump (15 PRs on 1 Dec.).

- Drop the `$schema` line from `biome.json`
- Drop the matching `$schema` check from the Lint workflow / tests (the hook rev ↔ npm package check stays)
- Where a test guarded the schema version, it now asserts that no `$schema` is pinned (as in ha-pet-card, ha-stock-card…)
- Where Dependabot ignored Biome, it now bumps it like the other hooks

No version bump: CI/config only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01F4sAn3GAwM9begEccbesqJ
