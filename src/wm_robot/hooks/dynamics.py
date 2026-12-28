"""潜空间动力学与一致性正则扩展钩子接口骨架。

未来挂接点参考：
- `src/tdmpc2/tdmpc2/common/world_model.py`（`WorldModel.next` / `WorldModel.encode`）
- `src/tdmpc2/tdmpc2/tdmpc2.py`（`TDMPC2._update` 中的 `consistency_loss`）
"""

from typing import Any, Callable, Dict, Protocol


class DynamicsHook(Protocol):
    """在世界模型训练更新阶段介入的扩展接口。"""

    name: str

    def auxiliary_loss(
        self,
        z_pred: Any,
        z_target: Any,
        z_prev: Any = None,
        action: Any = None,
        **kwargs: Any,
    ) -> Any:
        """返回附加的动力学/表征正则损失（标量 Tensor 或 0.0）。"""
        ...


class IdentityDynamicsHook:
    """默认透传实现：附加损失为 0，保持上游 TD-MPC2 原始训练目标不变。"""

    name = "identity"

    def auxiliary_loss(
        self,
        z_pred: Any,
        z_target: Any,
        z_prev: Any = None,
        action: Any = None,
        **kwargs: Any,
    ) -> float:
        return 0.0


_DYNAMICS_REGISTRY: Dict[str, Callable[..., DynamicsHook]] = {
    "identity": IdentityDynamicsHook,
}


def register_dynamics_hook(name: str, factory: Callable[..., DynamicsHook]) -> None:
    """注册新的动力学扩展钩子。"""
    _DYNAMICS_REGISTRY[name] = factory


def get_dynamics_hook(name: str = "identity", **kwargs: Any) -> DynamicsHook:
    """按名称实例化动力学钩子。"""
    if name not in _DYNAMICS_REGISTRY:
        available = ", ".join(sorted(_DYNAMICS_REGISTRY))
        raise KeyError(f"Unknown dynamics hook '{name}'. Available: {available}")
    return _DYNAMICS_REGISTRY[name](**kwargs)
