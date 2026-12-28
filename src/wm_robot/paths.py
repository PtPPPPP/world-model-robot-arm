"""项目统一路径常量管理。"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIGS_DIR = PROJECT_ROOT / "configs"
SRC_DIR = PROJECT_ROOT / "src"
PATCHES_DIR = SRC_DIR / "patches"
TDMPC2_DIR = SRC_DIR / "tdmpc2"
TDMPC2_PKG_DIR = TDMPC2_DIR / "tdmpc2"
LOGS_DIR = PROJECT_ROOT / "logs"
EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"
ASSETS_DIR = PROJECT_ROOT / "assets"
ASSETS_FIGURES_DIR = ASSETS_DIR / "figures"
VENV_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"

TDMPC2_UPSTREAM_REPO = "https://github.com/nicklashansen/tdmpc2.git"
TDMPC2_UPSTREAM_COMMIT = "332f19e4aba4bffe2dc736f45ea7f7bdc585903a"
TDMPC2_PATCH_FILE = PATCHES_DIR / "tdmpc2-metaworld-v3.patch"
