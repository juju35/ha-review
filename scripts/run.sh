#!/usr/bin/env bash
# Applique chaque patch sur main, pousse ci/drop-biome-schema, ouvre la PR et active le squash auto.
set -u; cd "$(dirname "$0")/.."; here=$PWD; work=$(mktemp -d)
for p in patches/*.patch; do r=$(basename "$p" .patch)
  gh pr list -R juju35/$r --head ci/drop-biome-schema --state all --json number -q '.[0].number' | grep -q . && { echo "$r: PR déjà là"; continue; }
  git clone -q --depth 1 https://github.com/juju35/$r "$work/$r" && cd "$work/$r" || continue
  git checkout -q -b ci/drop-biome-schema && git am -q "$here/$p" && git push -q -u origin ci/drop-biome-schema \
    && gh pr create -R juju35/$r -H ci/drop-biome-schema -B main -t 'ci: drop the versioned $schema from biome.json' -F "$here/pr-body.md" \
    && gh pr merge -R juju35/$r ci/drop-biome-schema --squash --auto || echo "ÉCHEC $r"
  cd "$here"
done
