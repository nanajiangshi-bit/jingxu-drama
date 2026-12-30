"""读逐句记录，不读取音视频或调用平台。"""
import argparse, csv, re
from pathlib import Path
FIELDS='句号ID 场次 成片时码 类别 说话人 应说正文 来源 独立声样 绑定角色 槽位证据 接话组 声线编号 实听正文 角色听感 画面关系 成片字幕 原速连看 核验证据 处理说明'.split()
def plain(s):
    return re.sub(r'[\s，。？！…、,.!?“”‘’—：:；;]+','',s)
def check(rows,expected):
    errors=[]
    if not rows or len(rows)!=expected:
        errors.append(f'锁本应核 {expected} 行，实有 {len(rows)} 行')
    seen=set()
    groups={}
    for i,row in enumerate(rows,2):
        r={k:(row.get(k) or '').strip() for k in FIELDS}
        def fail(info):
            errors.append(f"第{i}行 {r['句号ID']} {info}")
        for k in '句号ID 场次 成片时码 说话人 应说正文 核验证据'.split():
            if r[k] in ('','待核','无','-','待补'): fail(k+'缺失')
        if r['句号ID'] in seen: fail('句号ID重复')
        seen.add(r['句号ID'])
        kind=r['类别']
        source=r['来源']
        if kind not in ('对白','心声','回忆对白','画外延续','弹幕'): fail('类别未定')
        if r['角色听感']!='通过' or r['原速连看']!='通过': fail('需实听和原速连看')
        words=plain(r['应说正文'])
        if not words or words!=plain(r['实听正文']): fail('缺声、截字或实听不符')
        if not words or words!=plain(r['成片字幕']): fail('字幕不符或多标信息')
        if kind=='心声' and ('心声' in r['成片字幕'] or re.search(r'[（(].*?(?:OS|内心|旁白).*?[）)]',r['成片字幕'],re.I)): fail('心声标签外露')
        if kind=='弹幕':
            if source not in ('观众同拍','观众后配','观众原声'): fail('观众来源待核')
            if not r['声线编号'] or not r['接话组']: fail('缺观众声线或接话组')
            group=groups.setdefault(r['接话组'],{})
            for who,v in group.items():
                if (who==r['说话人'])!=(v==r['声线编号']): fail('接话组声线与观众不对应')
            group[r['说话人']]=r['声线编号']
        elif source=='角色补声':
            if r['独立声样'] in ('','无','待核','-','仅视频','视频头尾') or r['绑定角色']!=r['说话人'] or r['槽位证据'] in ('','无','待核','-','仅提示词','仅视频'):
                fail('缺独立声样、对应角色或实挂证据')
        elif source not in ('同期原声','原声恢复'): fail('角色原声缺失或来源未核')
        valid={'心声':('闭口','画外无抢嘴'),'画外延续':('画外无抢嘴',),'弹幕':('避让通过',)}
        if r['画面关系'] not in valid.get(kind,('口型通过','画外无抢嘴')): fail('说话关系或口型待核')
    return errors
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('table',type=Path)
    p.add_argument('--应核',type=int,required=True)
    a=p.parse_args()
    with a.table.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS: p.error('请沿用工作单列名和顺序')
        errors=check(list(reader),a.应核)
    if errors:
        print(*errors,sep='\n')
        return 1
    print('逐句记录检查通过。仍须人工比对锁本、实挂和成片。')
    return 0
if __name__=='__main__':
    raise SystemExit(main())
