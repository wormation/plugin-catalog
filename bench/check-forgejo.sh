#!/usr/bin/env bash
# Run from plugin-catalog. Never reuse an installation or tear down another bench.
set -euo pipefail
umask 077
if [[ $# != 3 ]]; then
  echo "Usage: bash bench/check-forgejo.sh SOURCE BUNDLE PREVIOUS_BUNDLE" >&2
  exit 2
fi
if [[ -e bench/.state ]] || [[ -n $(docker ps -aq --filter label=com.docker.compose.project=plugin-bench) ]]; then
  echo 'A plugin bench already exists. Finish that check first.' >&2
  exit 1
fi
export WORMATION_VERSION=${WORMATION_VERSION:-v0.67.1}
out=$(mktemp -d "${TMPDIR:-/tmp}/forgejo-check.XXXXXXXX")
echo "Local evidence: $out"
trap 'python3 bench/bench.py down' EXIT
python3 bench/bench.py up forgejo
bench/setup.sh forgejo
result=0
python3 -Bu bench/forgejo.py "$1" "$2" || result=1
python3 -Bu bench/forgejo_checks.py "$@" || result=1
uv run --with playwright python bench/forgejo_ui.py "$1" "$2" || result=1
uv run --with playwright python -u bench/forgejo_ui.py "$1" "$2" --forms-only || result=1
for file in forgejo-results.json forgejo-limits.json forgejo-lookups.json forgejo-checks.json forgejo-picker.png forgejo-run.png forgejo-forms.json; do
  cp "bench/.state/$file" "$out/" || result=1
done
exit "$result"
