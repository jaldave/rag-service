#!/usr/bin/env bash
# Fetch the benchmark corpus: a pinned snapshot of the Temporal documentation (MIT licensed).
# Output: corpus/temporal-docs/<path>, containing only the files listed in corpus/files.txt.
set -euo pipefail

SHA="f1601ac0ec97a2cb125ea3cc988e0e9c4fd62384"
REPO="https://github.com/temporalio/documentation.git"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$(mktemp -d)"
trap 'rm -rf "$SRC"' EXIT

git init -q "$SRC"
git -C "$SRC" remote add origin "$REPO"
git -C "$SRC" fetch -q --depth 1 origin "$SHA"
git -C "$SRC" checkout -q FETCH_HEAD

rm -rf "$ROOT/corpus/temporal-docs"
while IFS= read -r f; do
  mkdir -p "$ROOT/corpus/temporal-docs/$(dirname "$f")"
  cp "$SRC/docs/$f" "$ROOT/corpus/temporal-docs/$f"
done < "$ROOT/corpus/files.txt"

cp "$SRC/LICENSE.md" "$ROOT/corpus/LICENSE-temporal-docs.md"
echo "Fetched $(wc -l < "$ROOT/corpus/files.txt" | tr -d ' ') files at $SHA"
