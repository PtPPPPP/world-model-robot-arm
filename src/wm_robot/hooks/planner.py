"""TD-MPC2 规划阶段的终端 Q 聚合。"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, Protocol


class PlannerHook(Protocol):
    """在 MPPI 轨迹打分 / 价值估计阶段介入的扩展接口。"""

    name: str

    def aggregate_q(self, q_values: Any, **kwargs: Any) -> Any:
        """将集成 Q 值（例如 num_q=5）聚合成标量价值估计。"""
        ...


class IdentityPlannerHook:
    """默认透传实现：不修改上游 TD-MPC2 规划器行为。"""

    name = "identity"

    def aggregate_q(self, q_values: Any, **kwargs: Any) -> Any:
        return q_values


@dataclass(frozen=True)
class UncertaintyPlannerHook:
    """输入为逐头解码后的标量 Q，第一维为集成维。"""

    beta: float
    name = "ua_mppi"

    def aggregate_q(self, q_values, **kwargs):
        mean = q_values.mean(dim=0)
        if self.beta == 0:
            return mean
        std = (q_values.var(dim=0, correction=0) + 1e-8).sqrt()
        return mean - self.beta * std


_PLANNER_REGISTRY: Dict[str, Callable[..., PlannerHook]] = {
    "identity": IdentityPlannerHook,
    "ua_mppi": UncertaintyPlannerHook,
}


def register_planner_hook(name: str, factory: Callable[..., PlannerHook]) -> None:
    """注册新的规划器扩展钩子。"""
    _PLANNER_REGISTRY[name] = factory


def get_planner_hook(name: str = "identity", **kwargs: Any) -> PlannerHook:
    """按名称实例化规划器钩子。"""
    if name not in _PLANNER_REGISTRY:
        available = ", ".join(sorted(_PLANNER_REGISTRY))
        raise KeyError(f"Unknown planner hook '{name}'. Available: {available}")
    return _PLANNER_REGISTRY[name](**kwargs)
