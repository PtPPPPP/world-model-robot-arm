"""鲁棒性与 OOD 扰动环境封装接口骨架。

未来挂接点参考：`src/tdmpc2/tdmpc2/envs/metaworld.py` 中的 `MetaWorldWrapper`。
具体扰动类型（观测噪声、动作延迟、外力/摩擦扰动等）待用户后续明确。
"""

from dataclasses import dataclass
from typing import Any, Tuple


@dataclass
class PerturbationConfig:
    """扰动配置占位。"""

    mode: str = "none"
    obs_noise_std: float = 0.0
    action_noise_std: float = 0.0
    seed: int = 1


class PerturbationWrapper:
    """轻量环境扰动包装器占位（默认透传，无额外扰动）。"""

    def __init__(self, env: Any, config: PerturbationConfig | None = None) -> None:
        self.env = env
        self.config = config or PerturbationConfig()

    def reset(self, **kwargs: Any) -> Any:
        return self.env.reset(**kwargs)

    def step(self, action: Any) -> Tuple[Any, ...]:
        return self.env.step(action)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.env, name)
