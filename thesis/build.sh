#!/usr/bin/env bash
set -euo pipefail

THESIS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${THESIS_DIR}/.." && pwd)"
export BIBINPUTS="${ROOT_DIR}/papers:${BIBINPUTS:-}"
export PATH="${HOME}/.local/bin:${PATH}"

cd "${THESIS_DIR}"

OUT_PDF="draft-thesis.pdf"
TMP_BIB=""
cleanup() {
  if [[ -n "${TMP_BIB}" && -f "${TMP_BIB}" ]]; then
    rm -f "${TMP_BIB}"
  fi
}
trap cleanup EXIT

# Tectonic restricts parent-directory BibTeX lookup via BIBINPUTS; stage references.bib temporarily.
if [[ ! -f "${THESIS_DIR}/references.bib" && -f "${ROOT_DIR}/papers/references.bib" ]]; then
  cp -f "${ROOT_DIR}/papers/references.bib" "${THESIS_DIR}/references.bib"
  TMP_BIB="${THESIS_DIR}/references.bib"
fi

if command -v tectonic >/dev/null 2>&1; then
  echo "[build.sh] Using tectonic: $(command -v tectonic)"
  # Prefer cached offline build first; if a new package is needed, retry with proxy unset/default.
  if ! tectonic -C main.tex --keep-logs --keep-intermediates; then
    echo "[build.sh] Cached build failed; retrying online..."
    env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY \
      tectonic main.tex --keep-logs --keep-intermediates
  fi
  if [[ -f main.pdf ]]; then
    cp -f main.pdf "${OUT_PDF}"
    echo "[build.sh] Built ${THESIS_DIR}/${OUT_PDF}"
  else
    echo "[build.sh] ERROR: main.pdf not produced by tectonic" >&2
    exit 1
  fi
elif command -v xelatex >/dev/null 2>&1 && command -v bibtex >/dev/null 2>&1; then
  echo "[build.sh] tectonic not found; falling back to xelatex + bibtex"
  xelatex -interaction=nonstopmode -halt-on-error main.tex
  bibtex main
  xelatex -interaction=nonstopmode -halt-on-error main.tex
  xelatex -interaction=nonstopmode -halt-on-error main.tex
  cp -f main.pdf "${OUT_PDF}"
  echo "[build.sh] Built ${THESIS_DIR}/${OUT_PDF}"
else
  echo "[build.sh] ERROR: Neither tectonic nor xelatex+bibtex found in PATH." >&2
  exit 1
fi
