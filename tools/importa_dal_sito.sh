#!/usr/bin/env bash
# Copia dal repository del sito i file del modello e dello studio, a un commit preciso.
# Copies the model and study files from the site repository, at one exact commit.
#
#   tools/importa_dal_sito.sh <cartella del repository del sito> <commit>
#
# Copia file, non commit: la storia del repository del sito non entra qui.
# Scrive SOURCE con il commit e l'impronta sha256 di ogni file copiato.
# Si ferma se un file copiato contiene indirizzi e-mail, percorsi di un server
# o collegamenti a strumenti interni: questo repository e' pubblico.
set -euo pipefail

[ $# -eq 2 ] || { echo "uso: $0 <repository del sito> <commit>" >&2; exit 2; }
SITE=$1
REV=$2
HERE=$(cd "$(dirname "$0")/.." && pwd)

# sorgente nel sito -> destinazione qui
FILES=(
  "static/js/sim_model.js                  borgo/sim_model.js"
  "docs/studi/kalman/data.py               studio/kalman/data.py"
  "docs/studi/kalman/model.py              studio/kalman/model.py"
  "docs/studi/kalman/ekf.py                studio/kalman/ekf.py"
  "docs/studi/kalman/final.py              studio/kalman/final.py"
  "docs/studi/kalman/corner_backtest.py    studio/kalman/corner_backtest.py"
  "docs/studi/kalman/agents.py             studio/kalman/agents.py"
  "docs/studi/kalman/migration_by_age.py   studio/kalman/migration_by_age.py"
  "docs/studi/kalman/test_agents.py        studio/kalman/test_agents.py"
  "docs/studi/kalman/test_balance.py       studio/kalman/test_balance.py"
)

COMMIT=$(git -C "$SITE" rev-parse --verify "$REV^{commit}")
DATE=$(git -C "$SITE" show -s --format=%cI "$COMMIT")

# parole che non devono uscire dal sito: indirizzi e-mail, percorsi di un server, indirizzi di rete locali.
# (l'e-mail vuole un separatore prima: in Python "H@P" e' un prodotto di matrici)
DENY='(^|[[:space:]<"(:])[A-Za-z0-9._%+-]{2,}@[A-Za-z0-9-]{2,}(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}|/home/|/srv/|/var/www|localhost|127\.0\.0\.1|192\.168\.|10\.[0-9]+\.[0-9]+\.[0-9]+'
# chi ha una lista privata di parole in piu' (una espressione per riga) la passa cosi':
#   IMPORTA_DENY_FILE=/percorso/lista tools/importa_dal_sito.sh ...
if [ -n "${IMPORTA_DENY_FILE:-}" ]; then
  while IFS= read -r w; do [ -n "$w" ] && DENY="$DENY|$w"; done <"$IMPORTA_DENY_FILE"
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
for row in "${FILES[@]}"; do
  read -r src dst <<<"$row"
  mkdir -p "$TMP/$(dirname "$dst")"
  git -C "$SITE" show "$COMMIT:$src" >"$TMP/$dst"
  if grep -n -i -E "$DENY" "$TMP/$dst"; then
    echo "FERMO: $src contiene qualcosa che non puo' diventare pubblico (righe sopra)" >&2
    exit 1
  fi
done

{
  echo "# File copiati dal repository del sito del Pesco Innovation Hub."
  echo "# Non si modificano a mano: si rilancia tools/importa_dal_sito.sh."
  echo "# I commenti dei file copiati citano numeri di lavoro del repository del sito (come #1162):"
  echo "# qui non si possono aprire. Che cosa fanno i file lo spiegano README.md e studio/README.md."
  echo "commit $COMMIT"
  echo "data   $DATE"
  echo "#"
  echo "# sha256                                                            file qui <- file nel sito"
  for row in "${FILES[@]}"; do
    read -r src dst <<<"$row"
    mkdir -p "$HERE/$(dirname "$dst")"
    cp "$TMP/$dst" "$HERE/$dst"
    echo "$(sha256sum "$HERE/$dst" | cut -d' ' -f1)  $dst <- $src"
  done
} >"$HERE/SOURCE"

echo "copiati ${#FILES[@]} file dal commit $COMMIT ($DATE); impronte in SOURCE"
echo "ora: make test"
