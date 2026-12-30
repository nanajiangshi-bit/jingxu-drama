"""只读核对付费批次的本轮候选镜头。绝不调用生成接口，不替代授权。"""
import argparse
import json
from decimal import Decimal
from pathlib import Path


def amount(value, label, positive=False):
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite():
        raise ValueError(label + "应为有限数字")
    if value < 0 or (positive and value == 0):
        raise ValueError(label + "数值越界")
    return Decimal(value)


def known(s):
    return isinstance(s, str) and s.strip() not in {"", "-", "无", "未核", "待定", "待填", "待核"}


def unique(items):
    return isinstance(items, list) and all(map(known, items)) and len(items) == len(set(items))


def audit(data):
    errors = []
    if not isinstance(data, dict):
        raise ValueError("请输入一份批次对象")
    for key in ["批次", "定稿", "授权依据", "账号与平台", "画布", "模型"]:
        if not known(data.get(key)):
            errors.append("批次缺" + key)
    if data.get("示例") is not False:
        errors.append("示例或未确认的工作单，不可作为实际批次")
    if data.get("账号与平台") != data.get("当前账号与平台"):
        errors.append("当前账号或平台不符")
    if type(data.get("允许补拍")) is not bool:
        errors.append("补拍权限未核")
    if not unique(data.get("授权集号")) or not data["授权集号"]:
        raise ValueError("授权集号应为非空、不重复的字符串列表")
    remaining = amount(data["批次上限"], "批次上限") - amount(data["已结算"], "已结算") - amount(data["另占未结"], "另占未结")
    balance = data.get("可用余额")
    if balance is not None:
        remaining = min(remaining, amount(balance, "可用余额"))
    elif data.get("须先核余额", True) is not False:
        errors.append("余额未核")
    rows = data["本轮"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("本轮需要候选镜头")
    if "剩余条数" in data and (type(data["剩余条数"]) is not int or len(rows) > data["剩余条数"]):
        errors.append("剩余条数不足或格式错误")
    ids = [r["镜号"] for r in rows]
    if not unique(ids):
        raise ValueError("本轮镜号为空或重复")
    old = data["已提交镜号"]
    if not unique(old):
        raise ValueError("已提交镜号清单应去重，含未完成、失败与已完成")
    seats = data["已验位置"]
    if not isinstance(seats, dict):
        raise ValueError("已验位置应为场次到证据的映射")
    total = Decimal(0)
    first = set()
    independent = set()
    for row in rows:
        k = row["镜号"]
        def fail(reason):
            errors.append(k + " | " + reason)
        if k in old or row.get("状态") != "待提交":
            fail("先查已有任务或本轮状态，请勿重复提交")
        if row.get("集号") not in data["授权集号"]:
            fail("超出授权集号")
        if row.get("定稿") != data.get("定稿"):
            fail("底本已变")
        if "补拍原镜" not in row:
            fail("缺补拍原镜字段，首次拍摄填 null")
        elif row["补拍原镜"] is not None:
            if data.get("允许补拍") is not True or row["补拍原镜"] not in old:
                fail("补拍未获准或缺原镜记录")
        scene = row.get("场次")
        kind = row.get("类型")
        if not known(scene):
            fail("缺场次")
        elif kind == "续镜":
            point = seats.get(scene, {})
            if (not isinstance(point, dict) or not all(known(point.get(i)) for i in
                    ["镜号", "时码", "定位图", "站位与轴线"]) or point.get("镜号") in ids
                    or point.get("定稿") != data.get("定稿")):
                fail("同场位置未验或基准已变")
        elif kind == "定场":
            if scene in first:
                fail("同一场次只能先验一条定场")
            first.add(scene)
        elif kind != "独立" or not known(row.get("独立理由")):
            fail("缺定场、续镜或独立依据")
        else:
            independent.add(k)
        for label in ["画布", "模型"]:
            if row.get(label) != data.get(label):
                fail(label + "与批次不符")
        if not known(row.get("回读证据")) or row.get("参数与正文已核") is not True:
            fail("待核实际草稿、参数和正文")
        if not isinstance(row.get("计划槽"), list) or not all(map(known, row["计划槽"])) or row["计划槽"] != row.get("实挂槽"):
            fail("图音或帧槽缺失、错序或多挂")
        voices = row.get("需绑声样")
        if not isinstance(voices, dict) or not all(known(a) and known(b) for a,b in voices.items()) or voices != row.get("实绑声样"):
            fail("角色声样未核或错绑")
        elif any(v not in row.get("实挂槽", []) for v in voices.values()):
            fail("声样未在实际槽位")
        length = amount(row["秒"], k + "秒", True)
        if "每条最多秒" in data and length > amount(data["每条最多秒"], "每条最多秒", True):
            fail("超单条时长")
        speech = amount(row["试读秒"], k + "试读秒")
        if voices and not speech:
            fail("绑定角色发声但没有试读时长")
        if speech + amount(row["另留秒"], k + "另留秒") > length:
            fail("台词、停顿与动作装不下")
        price = amount(row["本条报价"], k + "本条报价")
        if "每秒上限" in data and price > length * amount(data["每秒上限"], "每秒上限"):
            fail("超每秒上限")
        total += price
    for row in rows:
        if row.get("类型") == "续镜" and row.get("场次") in first:
            errors.append(row["镜号"] + " | 新定场未验，不能与续镜同批发")
    if total > remaining:
        errors.append("本轮合计超出可用额度")
    if independent:
        print("声明独立的镜头（仍须核对依赖） " + "、".join(sorted(independent)))
    print(f"本轮 {len(rows)} 条，报价合计 {total}，本轮前可用上限 {remaining}")
    return errors


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    opt = cli.parse_args()
    try:
        errors = audit(json.loads(opt.file.read_text(encoding="utf-8-sig"), parse_float=Decimal))
    except (OSError, ValueError, TypeError, AttributeError, KeyError, ArithmeticError) as exc:
        cli.error(f"工作单无法核对，请检查列名或数据。{exc}")
    print("\n".join(errors) if errors else "表内未发现上述冲突。仍须核原件、实际授权及实时价格。")
    raise SystemExit(1 if errors else 0)
