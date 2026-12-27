"""Offline re-measurement of Ajie's EP01 S10/S36 G/H and optional I. Never submits jobs.

Pass the YuNet 2023mar and SFace 2021dec weights from OpenCV Zoo.
The shot masks are specific to these takes. Recheck the framing for any retakes.
"""
import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np


YUNET = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"
SFACE = {
    "2b0e941e6f16cc048c20aee0c8e31f569118f65d702914540f7bfdc14048d78a": "int8",
    "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79": "float",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def detect(model, image):
    h, w = image.shape[:2]
    model.setInputSize((w, h))
    _, rows = model.detect(image)
    return [] if rows is None else rows


def pick(rows, shot):
    """Exclude Lu Qi by composition, not by similarity to the reference."""
    candidates = []
    for row in rows:
        x, y, w, h = row[:4]
        cx = x + w / 2
        if (cx < 386 if shot == "S10" else 280 < cx < 570) and w >= 100:
            candidates.append(row)
    return max(candidates, key=lambda f: f[2] * f[3], default=None)


def pose(face):
    left, right, nose = face[4:10].reshape((3, 2))
    axis = right - left
    span = np.linalg.norm(axis)
    offset = (nose - (left + right) / 2) @ axis / max(span ** 2, 1)
    return float(span), float(offset)


def embed(model, image, face):
    crop = model.alignCrop(image, face)
    v = model.feature(crop).flatten().copy()
    return v / np.linalg.norm(v)


def measure(path, shot, detector, model):
    cap = cv2.VideoCapture(str(path))
    frames = []
    try:
        if cap.get(cv2.CAP_PROP_FPS) != 24:
            raise ValueError(f"Expected 24 fps: {path}")
        while True:
            ok, image = cap.read()
            if not ok:
                break
            if image.shape[:2] != (1344, 768):
                raise ValueError(f"Unexpected composition: {path}")
            face = pick(detect(detector, image), shot)
            f = len(frames)
            frames.append(None)
            if face is None:
                continue
            span, offset = pose(face)
            if span < 35 or abs(offset) > .30:
                continue
            # Sensitivity check: downsample (never enlarge) to 60 px between
            # the eyes, using the same landmarks, with no second detection.
            scale = min(1., 60 / span)
            smaller = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            reduced = face.copy()
            reduced[:14] *= scale
            frames[f] = (embed(model, image, face), span, offset, float(face[2]),
                         embed(model, smaller, reduced))
    finally:
        cap.release()
    if len(frames) != (107 if shot == "S10" else 124):
        raise ValueError(f"Missing frames: {path}")
    return frames


def summary(values):
    return [round(float(x), 4) for x in np.percentile(values, [10, 50, 90])]


def intervals(indices):
    ranges = []
    for i in indices:
        if not ranges or ranges[-1][1] != i - 1:
            ranges.append([i, i])
        else:
            ranges[-1][1] = i
    return ranges


def audit(root, detector_path, recognizer_path, *, hybrid=False):
    if sha(detector_path) != YUNET or sha(recognizer_path) not in SFACE:
        raise ValueError("Use unmodified OpenCV Zoo weights")
    detector = cv2.FaceDetectorYN_create(str(detector_path), "", (320, 320), 0.80)
    model = cv2.FaceRecognizerSF_create(str(recognizer_path), "")
    anchor = root / "assets/looks/CHAR-001-L01.png"
    front = cv2.imread(str(anchor))
    face, = detect(detector, front)
    ref = embed(model, front, face)
    result = dict(model=SFACE[sha(recognizer_path)], opencv=cv2.__version__,
                  anchor_sha256=sha(anchor), percentiles=[10, 50, 90])
    folder = root / "docs/EP01_角色设定板/近景实测"
    def plan(shot, group):
        base = folder / shot / "plan.json"
        original = json.loads(base.read_text(encoding="utf-8"))
        if group != "I":
            return original
        mixed = json.loads((base.parent / "plan-I.json").read_text(encoding="utf-8"))
        if mixed["baseline_sha256"] != sha(base) or any(
                mixed[k] != v for k, v in original.items() if k != "variants"):
            raise ValueError("G/H baseline changed")
        h, = [v for v in original["variants"] if v["id"] == "H"]
        i, = mixed["variants"]
        if i["id"] != "I" or any(h[k][1:] != i[k][1:] for k in ("refs", "hashes")):
            raise ValueError("Only picture 1 may change")
        return mixed

    for group in ("GHI" if hybrid else "GH"):
        variants = plan("S10", group)["variants"]
        variant, = [v for v in variants if v["id"] == group]
        board = (root / "docs" / variant["refs"][0]).resolve()
        if folder.parent.resolve() not in board.parents or sha(board) != variant["hashes"][0]:
            raise ValueError(f"Unverified board: {group}")
        image = cv2.imread(str(board))
        panel = image[:, :image.shape[1] // 4].copy()
        primary, = detect(detector, panel)
        result["panel_" + group] = dict(face_width=int(primary[2]),
                                         reference_cosine=round(float(embed(model, panel, primary) @ ref), 4))
        compare, equal = [], []
        matched = {}
        for shot in ("S10", "S36"):
            config = plan(shot, group)
            take, = [v for v in config["variants"] if v["id"] == group]
            if take["hashes"][0] != variant["hashes"][0]:
                raise ValueError("Input board changed between shots")
            path = folder / shot / f"{group}1.mp4"
            key = shot + group
            frames = measure(path, shot, detector, model)
            use = [i for i, v in enumerate(frames) if v is not None]
            # Preserve the original G/H clock window. I is looking down here.
            window = use if shot == "S10" else [i for i in use if 24 <= i < 54]
            if not window:
                raise ValueError(f"No eligible frames: {key}")
            feats = np.stack([frames[i][0] for i in window])
            compare.append(feats)
            # Same number of observations per group; no score-based selection.
            sample = np.linspace(0, len(window) - 1, 10, dtype=int)
            equal.append(feats[sample])
            if hybrid:
                # Chosen by visible action before scoring; clip I opens with
                # only three sharp frames looking at Lu Qi, then lowers her eyes.
                windows = ({"smile": ({"G": 32, "H": 0, "I": 24}[group], 6)}
                           if shot == "S10" else
                           {"down": (12 if group == "I" else 0, 6),
                            "look": (0 if group == "I" else 24, 3)})
                for label, (start, count) in windows.items():
                    subset = frames[start:start+count]
                    if len(subset) != count or any(row is None for row in subset):
                        raise ValueError(f"Cannot verify {key} {label}")
                    matched[label] = np.stack([row[0] for row in subset])
                    result[label+"_"+group] = dict(
                        first=start, n=count, reference_cosine=summary(matched[label] @ ref),
                        offset=summary([row[2] for row in subset]),
                        width=summary([row[3] for row in subset]))
            result[key] = dict(
                sha256=sha(path), total=len(frames), intervals=intervals(window),
                n=len(window), reference_cosine=summary(feats @ ref),
                equal_ten=summary(feats[sample] @ ref),
                downscaled=summary(np.stack([frames[i][4] for i in window]) @ ref),
                face_width=summary([frames[i][3] for i in window]),
                offset=summary([frames[i][2] for i in window]),
                within_clip=summary((feats @ feats.T)[np.triu_indices(len(window), 1)])
                if len(window) > 1 else None,
            )
        result["cross_" + group] = summary(compare[0] @ compare[1].T)
        result["cross_ten_" + group] = summary(equal[0] @ equal[1].T)
        if hybrid:
            for label in ("look", "down"):
                result["smile_to_"+label+"_"+group] = summary(matched["smile"] @ matched[label].T)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--detector", type=Path, required=True)
    parser.add_argument("--recognizer", type=Path, required=True)
    parser.add_argument("--hybrid", action="store_true", help="Include the I1 hybrid takes")
    args = parser.parse_args()
    cv2.setNumThreads(2)
    print(json.dumps(audit(args.project_root, args.detector, args.recognizer, hybrid=args.hybrid), indent=2))
