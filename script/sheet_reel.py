#!/usr/bin/env python3
"""离线合成 SEG 实片审片带。只拼接已有真实视频，不修改原片，不出声。"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw
from burn_subtitles import _pick_face, load_font_path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    folder = args.results.resolve().parent
    data = json.loads(args.results.read_text(encoding="utf-8"))
    if args.output.resolve().parent != folder or args.output.exists() or args.output.suffix != ".mp4":
        ap.error("只允许输出到同一审片目录的新 mp4")
    samples = {}
    for variant in data["variants"]:
        for clip in variant["clips"]:
            path = folder / Path(clip["src"]).name
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != clip["sha256"]:
                ap.error(f"片源异常：{path.name}")
            samples[variant["id"] + str(clip["round"])] = (path, variant["title"])
    pages = [
        ("第一轮", ["A1", "B1", "C1"], "看走位    /    从哪扇门进来？反打后，谁拿着篮子？"),
        ("第二轮", ["A2", "B2", "C2"], "看服装    /    最后一镜，田酥的白围腰还在吗？"),
        ("增加信息", ["C1", "D1", "E1"], "看交接    /    左列复用 C1。留意门梁、饼的缺口和茶客的手。"),
    ]
    font = lambda n: _pick_face(load_font_path(), n, ("W6", "Bold", "Medium"))
    with tempfile.TemporaryDirectory() as tmp:
        args_in, graph = [], []
        for i, (title, keys, tip) in enumerate(pages):
            board = Image.new("RGB", (1440, 1008), "#14191d")
            draw = ImageDraw.Draw(board)
            draw.text((23, 17), f"{data['segment']}  /  0{i+1}    {title}", "#e6b976", font=font(26))
            draw.text((1413, 18), "H3     /     768P     /     6 张参考     •     同步原速", "#abb9bd", font=font(22), anchor="ra")
            draw.text((24, 951), tip, "#e5eaea", font=font(25))
            start = 4 * i
            for j, key in enumerate(keys):
                video, label = samples[key]
                draw.text((24 + 472*j, 63), key, "#8cdaca", font=font(25))
                draw.text((82 + 472*j, 63), label, "white", font=font(24))
                args_in += ["-i", str(video)]
                graph.append(f"[{start+j}:v]scale=456:798:flags=lanczos,setsar=1,format=yuv420p[v{i}{j}]")
            plate = Path(tmp) / f"plate{i}.png"
            board.save(plate)
            args_in += ["-loop", "1", "-framerate", "24", "-i", str(plate)]
            prev = f"[{start+3}:v]"
            for j in range(3):
                dst = f"[p{i}{j}]"
                graph.append(f"{prev}[v{i}{j}]overlay={24+472*j}:120:shortest=1{dst}")
                prev = dst
        graph.append("[p02][p12][p22]concat=n=3:v=1:a=0[out]")
        subprocess.run(["ffmpeg", "-v", "error", "-n", *args_in, "-filter_complex", ";".join(graph),
                        "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(args.output)], check=True)


if __name__ == "__main__":
    main()
