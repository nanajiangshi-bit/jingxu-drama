"""Local record check only. No media inference, network, or file writes."""
import argparse
import json
import math
from pathlib import Path

STAGES = ("分镜", "回片", "成片")
COMMON = ("人物差异", "因果", "触发", "表演", "美术空间")
PROOF = ("剧情依据", "听到", "看到", "接戏")
VERDICTS = ("叙事", "口条", "表情", "机位", "美术")
EMPTY = {"", "无", "待补", "未核", "待定", "待修", "略", "同上", "-", "通过", "正常"}


def filled(value):
    return isinstance(value, str) and value.strip() not in EMPTY


def audit(data, stage):
    errors = []
    def fail(key, reason):
        errors.append(f"{key} | {reason}")
    def missing(obj, keys, prefix):
        for k in keys:
            if not filled(obj.get(k)):
                fail(prefix, "缺" + k)
    def unique(values):
        return (isinstance(values, list) and bool(values) and all(map(filled, values))
                and len(set(values)) == len(values))
    if not isinstance(data, dict) or not unique(data.get("应查场号")):
        return ["按本集底本填写唯一、非空的应查场号列表"]
    roster = data["应查场号"]
    records = data.get("逐场")
    if not isinstance(records, dict):
        return ["缺逐场记录"]
    for key in records.keys() - set(roster):
        fail(key, "未列入底本清单，核对集场号")
    for key in roster:
        scene = records.get(key)
        if not isinstance(scene, dict):
            fail(key, "漏场")
            continue
        if filled(scene.get("删并依据")) and filled(scene.get("去向")):
            continue
        missing(scene, COMMON, key)
        if type(scene.get("持续对话")) is not bool:
            fail(key, "须明确是否持续对话")
        order = scene.get("必看顺序")
        if "必看顺序" in scene and not unique(order):
            fail(key, "必看顺序须为非空且不重复的文字列表")
            order = None
        for level in dict.fromkeys(("分镜", stage)):
            tag = key + "/" + level
            part = scene.get(level)
            if not isinstance(part, dict):
                fail(tag, "无本阶段记录")
                continue
            missing(part, ("版本", "剧情依据"), tag)
            if level != "分镜":
                missing(part, PROOF[1:], tag)
                for label in VERDICTS:
                    if part.get(label) != "通过":
                        fail(tag, label + "待复核")
            shots = part.get("镜头")
            if not isinstance(shots, list) or not shots:
                fail(tag, "没有逐镜记录")
                continue
            shown = []
            views = set()
            prev = -1
            for i, shot in enumerate(shots, 1):
                at = f"{tag}/镜{i}"
                if not isinstance(shot, dict):
                    fail(at, "缺镜头数据")
                    continue
                missing(shot, ("原始视点", "对象", "切点"), at)
                if "首次呈现" in shot:
                    marks = shot["首次呈现"]
                    if order is None:
                        fail(at, "缺有效的场级必看顺序")
                    if not unique(marks):
                        fail(at, "首次呈现须为非空且不重复的文字列表")
                    else:
                        shown.extend(marks)
                    missing(shot, ("变化证据",), at)
                t = shot.get("秒")
                if (type(t) not in (int, float) or not math.isfinite(t) or t < 0 or t <= prev):
                    fail(at, "按本阶段时间线填写递增起秒")
                else:
                    prev = t
                role = shot.get("内容")
                if role not in ("人物", "细节", "环境"):
                    fail(at, "内容应为人物、细节或环境")
                if role == "人物" and filled(shot.get("原始视点")):
                    views.add(shot["原始视点"].strip())
            if order is not None and shown != order:
                fail(tag, f"关键转折漏项、重复或错序，应见 {order}，记录为 {shown}")
            if scene.get("持续对话"):
                missing(part, ("听者反应",), tag)
                if len(views) < 2 and not (filled(part.get("单机依据")) and filled(part.get("关系变化"))):
                    fail(tag, "持续对话仅有单一人物视点，查反打与反应")
    return errors


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("record", type=Path)
    p.add_argument("stage", choices=STAGES)
    args = p.parse_args()
    try:
        problems = audit(json.loads(args.record.read_text(encoding="utf-8-sig")), args.stage)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print("\n".join(problems) if problems else args.stage + "记录完整，画面与声音须实审。")
    raise SystemExit(1 if problems else 0)
