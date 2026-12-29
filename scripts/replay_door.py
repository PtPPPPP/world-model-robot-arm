#!/usr/bin/env python3
"""Render a paired hold diagnostic only after checking it against saved trajectories."""
import csv
from pathlib import Path

import hydra
import imageio.v2 as imageio
import numpy as np
import torch
from hydra.utils import to_absolute_path
from PIL import Image, ImageDraw, ImageFont

from screen_planner import TDMPC2, TDMPC2_PKG_DIR, make_env, parse_cfg, rollout, set_seed

ROOT = Path(__file__).resolve().parents[1]


def compose(frames, pair, seed):
    font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    normal = ImageFont.truetype(font_path, 17, index=2)
    heading = ImageFont.truetype(font_path, 21, index=2)
    for t in range(100):
        img = Image.new("RGB", (816, 544), "#112437")
        draw = ImageDraw.Draw(img)
        draw.text((16, 7), f"开门仿真    /    场景 {seed}", font=heading)
        draw.text((800, 9), f"控制步  {t+1:03d} / 100", font=normal, anchor="rt")
        for x, mode, title in [(16, "A0", "原规划器"), (416, "hold", "达标后保持位置")]:
            # The patched corner2 camera looks at the tabletop upside down.
            img.paste(Image.fromarray(np.rot90(frames[mode][t], 2)), (x, 76))
            draw.text((x, 41), title, font=heading)
            ok = pair[mode]["success_trace"][t] == "1"
            error = float(pair[mode]["error_mm"].split()[t])
            color = "#74e4c5" if ok else "#ffbf85"
            label = "达标" if ok else "未达标"
            draw.text((x, 467), f"横向误差  {error:5.1f} mm    /    阈值  80 mm", font=normal)
            draw.text((x + 384, 467), label, font=normal, fill=color, anchor="ra")
            draw.rectangle((x, 508, x+383, 519), fill="#344e64")
            for i, flag in enumerate(pair[mode]["success_trace"][:t+1]):
                left, right = round(i*3.84), round((i+1)*3.84)
                draw.rectangle((x+left, 508, x+right-1, 519),
                               fill="#74e4c5" if flag == "1" else "#ffbf85")
        yield np.asarray(img)


@hydra.main(version_base="1.3", config_path=str(TDMPC2_PKG_DIR), config_name="config")
def main(cfg):
    cfg = parse_cfg(cfg)
    if cfg.task != "mw-door-open" or cfg.compile or cfg.seed != 201:
        raise ValueError("Replay requires task=mw-door-open compile=false seed=201")
    with (ROOT / "experiments/planner-screen/hold.csv").open() as f:
        pair = {r["mode"]: r for r in csv.DictReader(f) if int(r["seed"]) == cfg.scene}
    torch.set_float32_matmul_precision("high")
    torch.backends.cudnn.benchmark = True
    frames = {"A0": [], "hold": []}
    set_seed(cfg.seed)
    make_env(cfg).close()
    agent = TDMPC2(cfg)
    agent.load(torch.load(to_absolute_path(cfg.checkpoint), map_location="cpu", weights_only=True))
    for mode in frames:
        set_seed(cfg.scene)
        env = make_env(cfg)
        try:
            row = rollout(agent, env, cfg.scene, hold=mode == "hold", frames=frames[mode])
        finally:
            env.close()
        for key in ("initial_sha256", "success_trace", "error_mm", "reward"):
            if str(row[key]) != pair[mode][key]:
                raise RuntimeError(f"Replay mismatch in {mode}: {key}")
    path = ROOT / f"logs/door_comparison_{cfg.scene}.mp4"
    with imageio.get_writer(path, fps=12, quality=8) as writer:
        for frame in compose(frames, pair, cfg.scene):
            writer.append_data(frame)
    print(path)


if __name__ == "__main__":
    main()
