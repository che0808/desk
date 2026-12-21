#!/usr/bin/env bash
# Keep the brain's private notes in the PRIVATE repo che0808/brain-data (a sibling checkout:
# ../brain-data). This public repo only holds code; personal data never lands here.
#   brain/sync.sh pull   brain-data -> brain/*/private   (start of a session)
#   brain/sync.sh push   brain/*/private -> brain-data, commit, push (after anything is learned)
# Mapping: brain/private -> brain-data/profile/ ; brain/<area>/private -> brain-data/<area>/
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${BRAIN_DATA:-$(cd "$ROOT/.." && pwd)/brain-data}"
[ -d "$DATA/.git" ] || { echo "brain-data not checked out at $DATA (attach che0808/brain-data to the session)"; exit 0; }
pairs() {
  echo "$ROOT/brain/private|$DATA/profile"
  for d in "$ROOT"/brain/*/; do
    a="$(basename "$d")"; [ "$a" = private ] && continue
    echo "$ROOT/brain/$a/private|$DATA/$a"
  done
}
case "${1:-}" in
  pull)
    git -C "$DATA" pull -q --ff-only 2>/dev/null || true
    pairs | while IFS='|' read -r local remote; do
      [ -d "$remote" ] || continue
      mkdir -p "$local"
      # -u: never clobber a newer local file. SQLite files: never copy sidecars (-wal/-shm/-journal),
      # and never overwrite a local database that exists (it may be open; copying corrupts it).
      ( cd "$remote" && find . -type f ! -name '*.db-wal' ! -name '*.db-shm' ! -name '*.db-journal' -print0 ) |
        while IFS= read -r -d '' f; do
          case "$f" in *.db) [ -e "$local/$f" ] && continue;; esac
          mkdir -p "$local/$(dirname "$f")"; cp -a -u "$remote/$f" "$local/$f"
        done
    done
    echo "brain-data pulled";;
  push)
    pairs | while IFS='|' read -r local remote; do
      [ -d "$local" ] || continue
      [ -n "$(ls -A "$local" 2>/dev/null)" ] || continue
      mkdir -p "$remote"; cp -a "$local"/. "$remote"/
      # SQLite: replace the raw copy with a consistent snapshot; drop sidecars from the mirror.
      find "$remote" \( -name '*.db-wal' -o -name '*.db-shm' -o -name '*.db-journal' \) -delete
      ( cd "$local" && find . -name '*.db' -type f -print0 ) | while IFS= read -r -d '' f; do
        python3 -c 'import sqlite3,sys; s=sqlite3.connect(sys.argv[1],timeout=30); d=sqlite3.connect(sys.argv[2]); s.backup(d); d.close()' "$local/$f" "$remote/$f.tmp" && mv "$remote/$f.tmp" "$remote/$f"
      done
    done
    find "$DATA" -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
    cd "$DATA"
    # The Mac session owns this folder; never overwrite it with an older local copy.
    git checkout -q -- upgrade/youtube-mac 2>/dev/null || true
    if [ -n "$(git status --porcelain)" ]; then
      git add -A
      git commit -qm "brain: sync $(date -u +%Y-%m-%dT%H:%MZ)"
    fi
    # Another session (e.g. the owner's Mac) may have pushed: merge its commits, never force.
    # Report the real outcome: "pushed" only when GitHub has everything.
    for i in 1 2 3 4; do
      git fetch -q origin main 2>/dev/null || { sleep $((2**i)); continue; }
      if [ "$(git rev-list --count HEAD..origin/main)" != 0 ]; then
        git merge -q --no-edit origin/main >/dev/null 2>&1 || { git merge --abort 2>/dev/null; echo "brain-data: MERGE CONFLICT, NOT pushed (saved locally only)"; exit 1; }
      fi
      [ "$(git rev-list --count origin/main..HEAD)" = 0 ] && { echo "brain-data: up to date on GitHub"; exit 0; }
      git -c push.negotiate=true push -q origin HEAD:main 2>/dev/null && { echo "brain-data pushed"; exit 0; }
      sleep $((2**i))
    done
    echo "brain-data: PUSH FAILED (saved locally only)"; exit 1;;
  *) echo "usage: brain/sync.sh pull|push"; exit 1;;
esac
