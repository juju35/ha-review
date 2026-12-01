# ha-review

Suivi des chantiers transverses sur les dépôts ha-* (pour pouvoir reprendre en cas de coupure).
L'ancien contenu (revue du 27 nov. 2026) reste dans l'historique git.

## Chantier en cours : drop-biome-schema (1er déc. 2026)

**Problème.** Dependabot bumpe le hook Biome de `.pre-commit-config.yaml` (`rev` + `additional_dependencies`)
mais jamais `biome.json` ; le `$schema` versionné (`biomejs.dev/schemas/X.Y.Z/schema.json`) cassait donc la CI
de chaque PR Biome (15 PR le 1er déc.).

**Correctif retenu** (retirer le `$schema` plutôt qu'un workflow auto-correctif) :
- supprimer la ligne `$schema` de `biome.json` ;
- retirer la vérif `$schema` du workflow Lint (`lint.yml`) — la vérif `rev` ↔ `additional_dependencies` reste ;
- tests qui vérifiaient la version du schéma (`tests/test_workflows.py`, `test/tooling.test.mjs`) : ils
  vérifient désormais qu'aucun `$schema` n'est présent (convention déjà en place sur pet, stock, seedbox,
  certificate, saint-of-the-day) ;
- `dependabot.yml` qui ignorait Biome (`*biomejs*`) : retirer l'ignore.

Commit / PR : `ci: drop the versioned $schema from biome.json` (identité juju35, pas de bump ni de CHANGELOG),
branche `ci/drop-biome-schema`, squash-merge au vert.

## État

`progress.json` : `merged` (dépôts faits, n° de PR), `no_change_needed`, `remaining` (à faire).

## Reprendre

- Sur le Mac (gh connecté) : `./scripts/run.sh` — applique `patches/<repo>.patch` sur main, pousse la branche,
  ouvre la PR (`pr-body.md`) et active le squash auto ; saute les dépôts qui ont déjà la PR.
- Dans une session Claude : attacher les dépôts de `remaining` (accès push), puis pour chacun
  `git clone --depth 1`, `python3 scripts/drop_schema.py <repo>` puis `python3 scripts/extra.py <repo>`,
  vérifier qu'il ne reste aucune mention de schéma dans `lint.yml`, commit, push, PR, merge au vert ;
  mettre `progress.json` à jour.
- Si main a bougé et qu'un patch ne s'applique plus, le régénérer avec les scripts.
