"""重放辅助组拿到的候选卡。输入仅为题面、画幅；不读评语、答案或投票。"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "script"))
from knowledge import Library, read, render  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", action="store_true", help="列出题面与召回正文校验值、卡号")
    parser.add_argument("--check", action="store_true", help="与首轮快照比对")
    args = parser.parse_args()
    library = Library(version=1)  # 首轮固定用 v1 卡库和评分，仍从题面重新检索再核对快照。
    spec = HERE / "scenes.yaml"
    packet, ids = [], {}
    for scene in read(spec)["scenes"]:
        cards = library.lookup("scene-writer", scene["brief"], scene["ratio"])
        ids[scene["id"]] = [card["id"] for card in cards]
        packet.append(f'{scene["id"]}\n{render(cards)}')
    text = "\n\n".join(packet)
    result = {"scenes_sha256": hashlib.sha256(spec.read_bytes()).hexdigest(),
              "context_sha256": hashlib.sha256(text.encode()).hexdigest(), "ids": ids}
    if args.check:
        if result != read(HERE / "retrieved.yaml"):
            sys.exit("题面、召回或卡片内容与首轮不一致，旧票不能代表新版本。")
        print("题面与辅助组上下文一致。")
    elif args.manifest:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(text)


if __name__ == "__main__":
    main()
