#!/usr/bin/env bash
set -euo pipefail

# 一键检出官方 TD-MPC2 指定 commit 并应用本仓库 Meta-World v3 最小适配补丁
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TDMPC2_DIR="${ROOT_DIR}/src/tdmpc2"
PATCH_FILE="${ROOT_DIR}/src/patches/tdmpc2-metaworld-v3.patch"
UPSTREAM_REPO="https://github.com/nicklashansen/tdmpc2.git"
UPSTREAM_COMMIT="332f19e4aba4bffe2dc736f45ea7f7bdc585903a"

if [[ ! -d "${TDMPC2_DIR}" ]]; then
  echo "[setup] Cloning ${UPSTREAM_REPO} -> ${TDMPC2_DIR}"
  git clone "${UPSTREAM_REPO}" "${TDMPC2_DIR}"
fi

echo "[setup] Checking out commit ${UPSTREAM_COMMIT}"
git -C "${TDMPC2_DIR}" fetch --depth 1 origin "${UPSTREAM_COMMIT}" || true
git -C "${TDMPC2_DIR}" checkout "${UPSTREAM_COMMIT}"

if [[ -f "${PATCH_FILE}" ]]; then
  if git -C "${TDMPC2_DIR}" apply --check "${PATCH_FILE}" 2>/dev/null; then
    echo "[setup] Applying ${PATCH_FILE}"
    git -C "${TDMPC2_DIR}" apply "${PATCH_FILE}"
  else
    echo "[setup] Patch already applied or conflicts detected; please check 'git -C src/tdmpc2 status'."
  fi
else
  echo "[setup] Patch file not found: ${PATCH_FILE}" >&2
  exit 1
fi

echo "[setup] Done."
