"""可插拔扩展钩子注册表。

说明：此处仅定义接口骨架与默认透传实现；具体改进算法待用户后续拍板后实现并注册，
再按需通过最小补丁挂接到 `src/tdmpc2/tdmpc2/`。
"""

from .dynamics import DynamicsHook, IdentityDynamicsHook, get_dynamics_hook, register_dynamics_hook
from .env_perturb import PerturbationConfig, PerturbationWrapper
from .planner import IdentityPlannerHook, PlannerHook, get_planner_hook, register_planner_hook

__all__ = [
    "PlannerHook",
    "IdentityPlannerHook",
    "register_planner_hook",
    "get_planner_hook",
    "DynamicsHook",
    "IdentityDynamicsHook",
    "register_dynamics_hook",
    "get_dynamics_hook",
    "PerturbationConfig",
    "PerturbationWrapper",
]
