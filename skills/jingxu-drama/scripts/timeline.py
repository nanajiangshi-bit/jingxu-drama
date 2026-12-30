"""核算单条剪辑时间线，所有时长单位为秒。"""
import argparse
import json
from decimal import Decimal
from pathlib import Path


def seconds(value):
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite() or value < 0:
        raise ValueError("时长须为非负有限数字")
    return Decimal(value)


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_float=Decimal)
    target = seconds(data["目标"])
    rows = data["镜头"]
    if not target or not isinstance(rows, list) or not rows:
        raise ValueError("需正数目标与非空镜头列表")
    end = available = Decimal(0)
    shots = {}
    problems = []
    for row in rows:
        if not isinstance(row, dict) or set(row) - {"镜号", "秒", "叠化", "对白", "留白"}:
            raise ValueError("检查镜头字段")
        key = row["镜号"]
        if not isinstance(key, str) or not key.strip() or key.strip() in shots:
            raise ValueError("镜号须为唯一非空文字")
        key = key.strip()
        length = seconds(row["秒"])
        overlap = seconds(row.get("叠化", 0))
        if not length or overlap > min(length, available):
            raise ValueError(f"{key} 镜长或叠化越界")
        start = end - overlap
        end = start + length
        available = length - overlap
        need = seconds(row.get("对白", 0)) + seconds(row.get("留白", 0))
        if need > length:
            problems.append(f"{key} 对白及留白超出 {need-length} 秒")
        shots[key] = (start, end, available)
    return target, end, shots, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("previous", nargs="?")
    args = parser.parse_args()
    try:
        target, end, shots, problems = read(args.current)
        old = read(args.previous) if args.previous else None
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
        parser.error(str(exc))
    for key, (start, stop, net) in shots.items():
        print(f"{key} {start}–{stop} 秒，净增 {net} 秒，剩余 {target-stop} 秒")
    print(f"目标 {target} 秒，合计 {end} 秒，余量 {target-end} 秒")
    if old:
        print(f"较上版 {end-old[1]:+} 秒")
        for key in dict.fromkeys([*old[2], *shots]):
            change = shots.get(key, (0, 0, 0))[2] - old[2].get(key, (0, 0, 0))[2]
            if change:
                print(f"{key} 净变化 {change:+} 秒")
    for issue in problems:
        print(issue)
    return int(bool(problems) or end != target)


if __name__ == "__main__":
    raise SystemExit(main())
