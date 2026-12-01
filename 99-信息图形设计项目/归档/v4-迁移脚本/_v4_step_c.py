# -*- coding: utf-8 -*-
"""V4 迁移 · 第三步（C）：修复残留断链 + 重生成案例索引。
多重尝试：当前基准 → 新旧目录名互换 → 案例局部文件名映射 → 原基准(搬运/归档文档) → 全库唯一 basename。
"""
import os, re, json, glob, posixpath, csv, collections
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
os.chdir(ROOT)

MV = json.load(open(HERE + '/_v4_moves.json', encoding='utf-8'))
FILE_MAP = dict(MV['FILE_MAP'])
DIR_MOVES = list(MV['DIR_MOVES'])
ARCH = '99-信息图形设计项目/归档'

CASE_KEYS = [
    ('01-混合型-Mixed-Charts', 'CASE-0004-绘画编目', 'CASE-0001-绘画编目'),
    ('01-混合型-Mixed-Charts', 'CASE-0007-多主题混合统计', 'CASE-0002-多主题混合统计'),
    ('02-文字型列表型-Informational-List', 'CASE-0005-电路符号图鉴', 'CASE-0001-电路符号图鉴'),
    ('02-文字型列表型-Informational-List', 'CASE-0008-人物文字列表', 'CASE-0002-人物文字列表'),
    ('03-时间轴型-Timeline', 'CASE-0001-编年曲线', 'CASE-0001-编年曲线'),
    ('03-时间轴型-Timeline', 'CASE-0009-包豪斯时间轴', 'CASE-0002-包豪斯时间轴'),
    ('04-示意图型-How-to', 'CASE-0010-分层三明治', 'CASE-0001-分层三明治'),
    ('05-流程图型-Process', 'CASE-0011-城市流程路线', 'CASE-0001-城市流程路线'),
    ('06-比较型-Comparison', 'CASE-0012-体育人物比较', 'CASE-0001-体育人物比较'),
    ('07-地标型-Location', 'CASE-0003-美国疫情地图', 'CASE-0001-美国疫情地图'),
    ('07-地标型-Location', 'CASE-0006-城市空间规划图', 'CASE-0002-城市空间规划图'),
    ('07-地标型-Location', 'CASE-0013-轨道交通网络', 'CASE-0003-轨道交通网络'),
    ('08-图片式-Photo-graphic', 'CASE-0014-摄影嵌入图表', 'CASE-0001-摄影嵌入图表'),
    ('09-层级表现型-Hierarchical', 'CASE-0002-进化层级图', 'CASE-0001-进化层级图'),
    ('15-编年编目复合型-Hybrid', 'CASE-0015-宇宙旅程混合图', 'CASE-0001-宇宙旅程混合图'),
    ('16-三维型-3D', 'CASE-0016-轴测分层生态图', 'CASE-0001-轴测分层生态图'),
]
TYPE_RENAME = {
    '02-文字型列表型-Informational-List': '02-文本型信息图形-Informational-List',
    '11-文字可视化-Visualized-Text': '11-文字型信息图-Visualized-Text',
    '14-手稿型-Sketch': '14-手稿型-Hand-drawn',
}

# 双向互换前缀对（新↔旧）
SWAPS = [
    ('05-Gestalt视觉组织原则', '05-格式塔知觉规则'),
    ('04-统计图形分析', '04-信息可视化风格'),
] + [(newt, oldt) for oldt, newt in TYPE_RENAME.items()] + [
    ('02-信息图形类型案例/%s/案例/%s' % (TYPE_RENAME.get(o, o), n), '02-信息图形类型案例/%s/案例/%s' % (o, c))
    for o, c, n in CASE_KEYS
]

# 搬运文档的原始基准
OLD_BASE = {
    '00-信息图形设计链路/02-九阶段设计流程规范.md': '06-主题信息图形设计',
    '00-信息图形设计链路/03-设计规范与数字资产前置原则.md': '02-信息图形类型案例',
    '02-信息图形类型案例/案例录入与知识回写规范.md': '02-信息图形类型案例',
    '03-ISOTYPE信息图/01-历史与文献.md': '03-ISOTYPE信息图',
    '03-ISOTYPE信息图/03-案例库/00-案例研究索引.md': '02-信息图形类型案例',
    '03-ISOTYPE信息图/04-设计实践规范.md': '03-ISOTYPE信息图',
    '04-统计图形分析/00-统计图形分析说明.md': '04-信息可视化风格',
    '04-统计图形分析/01-统计图形数据模型与编码机制.md': '04-统计图形分析',
    '04-统计图形分析/03-统计图形实战应用与变体汇编.md': '04-统计图形分析',
    '07-信息轮盘测定/00-信息轮盘概念与评估体系.md': '02-信息图形类型案例',
    '07-信息轮盘测定/01-信息轮盘测定表与诊断模板.md': '02-信息图形类型案例',
}


def old_base_of(p):
    if p in OLD_BASE:
        return OLD_BASE[p]
    if p.startswith(ARCH + '/02-案例旧体例（V4前）/'):
        rest = p[len(ARCH + '/02-案例旧体例（V4前）/'):]
        parts = rest.split('/')
        if len(parts) >= 3:
            newt, newcase, _fn = parts[0], parts[1], parts[2]
            for o, c, n in CASE_KEYS:
                if TYPE_RENAME.get(o, o) == newt and n == newcase:
                    return '02-信息图形类型案例/%s/案例/%s' % (o, c)
    pre = [
        (ARCH + '/02-层规范（V4前）/', '02-信息图形类型案例/'),
        (ARCH + '/06-主题信息图形设计（V4前）/', '06-主题信息图形设计/'),
        (ARCH + '/docs/', 'docs/'),
        (ARCH + '/scripts/', 'scripts/'),
        (ARCH + '/github-workflows/', '.github/workflows/'),
        (ARCH + '/05-层文档（V4前）/', '05-格式塔知觉规则/'),
        (ARCH + '/04-层文档（V4前）/', '04-信息可视化风格/'),
    ]
    for a, b in pre:
        if p.startswith(a):
            if b.endswith('/'):
                return b[:-1]
            return b
    if p == ARCH + '/顶层README（V3.3）.md':
        return '.'
    if p == ARCH + '/01-层README（V4前）.md':
        return '01-信息图形数据逻辑'
    if p == ARCH + '/03-层README（V4前）.md':
        return '03-ISOTYPE信息图'
    return None


CASE_LOCAL = {
    '分析.md': '00-案例概览与原图来源.md',
    'README.md': '00-案例概览与原图来源.md',
    '原图来源.md': '00-案例概览与原图来源.md',
    '数据字典.md': '02-基础数据集.md',
    '基础数据集.csv': '02-基础数据集.csv',
    '辅助指标.csv': '02-辅助指标.csv',
}
CASE_DIR_RE = re.compile(r'^02-信息图形类型案例/[^/]+/案例/CASE-[^/]+$')


def A(p):
    return p.replace('/', os.sep)


def exists(p):
    return os.path.isfile(A(p)) or os.path.isdir(A(p))


def read(p):
    return open(A(p), encoding='utf-8').read()


def write(p, s):
    d = os.path.dirname(A(p))
    if d:
        os.makedirs(d, exist_ok=True)
    with open(A(p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def remap(rp):
    rp = posixpath.normpath(rp)
    if rp in FILE_MAP:
        return FILE_MAP[rp]
    for old, new in sorted(DIR_MOVES, key=lambda x: -len(x[0])):
        if rp == old or rp.startswith(old + '/'):
            return new + rp[len(old):]
    return None


def variants(rp):
    cands = [rp]
    for a, b in SWAPS:
        if rp == a or rp.startswith(a + '/'):
            cands.append(b + rp[len(a):])
    return cands


def resolve(rp, cur_base):
    """返回应指向的新 repo 路径（存在者），否则 None。"""
    rp = posixpath.normpath(rp)
    # 1) 已存在（含 URL 解码）
    if exists(rp) or exists(unquote(rp)):
        return rp
    # 2) 互换变体 → remap / 存在
    for c in variants(rp):
        m = remap(c)
        if m and (exists(m) or exists(unquote(m))):
            return m
        if c != rp and exists(c):
            return c
    # 3) 案例局部文件名
    d, b = posixpath.split(rp)
    if b in CASE_LOCAL and (CASE_DIR_RE.match(d) or CASE_DIR_RE.match(unquote(d))):
        cand = d + '/' + CASE_LOCAL[b]
        if exists(cand):
            return cand
    if b == '原图.webp':
        du = unquote(d)
        if CASE_DIR_RE.match(d) or CASE_DIR_RE.match(du):
            ws = [x for x in os.listdir(A(du)) if x.endswith(('.webp', '.png'))]
            if len(ws) == 1:
                return du + '/' + ws[0]
    # 4) 原始基准
    ob = old_base_of(cur_file[0])
    if ob:
        rp2 = posixpath.normpath(posixpath.join(ob, rp if not rp.startswith('..') else rp))
        rp2 = posixpath.normpath(posixpath.join(ob, posixpath.relpath(rp, cur_base))) if rp.startswith('/') else rp2
        # 直接用 target 原文按 old_base 解析在调用方处理
    return None


cur_file = [None]
LINK_RE = re.compile(r'(!\[[^\]\n]*\]|\[[^\]\n]*\])\(([^)\n]+)\)')

# basename 全局索引（唯一命中兜底）
name_index = collections.defaultdict(list)
for p in glob.glob(A('**/*'), recursive=True):
    q = p.replace(os.sep, '/')
    if q.startswith(('.workbuddy', '.git/')):
        continue
    if os.path.isfile(A(q)):
        name_index[q.split('/')[-1]].append(q)
name_index = {k: v for k, v in name_index.items() if len(v) == 1}

stats = collections.Counter()
still_broken = []
for md in glob.glob(A('**/*.md'), recursive=True):
    p = md.replace(os.sep, '/')
    if p.startswith(('.workbuddy', '.git')):
        continue
    cur_file[0] = p
    base = posixpath.dirname(p)
    ob = old_base_of(p)
    t = read(p)
    orig = t

    def repl(m):
        label, target = m.group(1), m.group(2)
        if target.startswith(('http://', 'https://', 'mailto:', '#')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
            return m.group(0)
        pathpart = target.split('#')[0]
        anchor = ('#' + target.split('#', 1)[1]) if '#' in target else ''
        if not pathpart:
            return m.group(0)
        stats['total'] += 1
        rp = posixpath.normpath(posixpath.join(base, pathpart))
        # 1) 当前基准
        if exists(rp) or exists(unquote(rp)):
            stats['ok_cur'] += 1
            return m.group(0)
        # 2) 互换变体
        for c in variants(rp):
            mm = remap(c)
            if mm and (exists(mm) or exists(unquote(mm))):
                stats['swap'] += 1
                return label + '(' + posixpath.relpath(mm, base) + anchor + ')'
        # 3) 案例局部
        d, b = posixpath.split(rp)
        du = unquote(d)
        hit = None
        if b in CASE_LOCAL and (CASE_DIR_RE.match(d) or CASE_DIR_RE.match(du)):
            cand = du + '/' + CASE_LOCAL[b]
            if exists(cand):
                hit = cand
        if not hit and b == '原图.webp' and (CASE_DIR_RE.match(d) or CASE_DIR_RE.match(du)):
            ws = [x for x in os.listdir(A(du)) if x.endswith(('.webp', '.png'))]
            if len(ws) == 1:
                hit = du + '/' + ws[0]
        if hit:
            stats['case_local'] += 1
            return label + '(' + posixpath.relpath(hit, base) + anchor + ')'
        # 4) 原始基准（搬运/归档文档）
        if ob:
            rp2 = posixpath.normpath(posixpath.join(ob, pathpart))
            for c in variants(rp2):
                mm = remap(c)
                if mm and (exists(mm) or exists(unquote(mm))):
                    stats['old_base'] += 1
                    return label + '(' + posixpath.relpath(mm, base) + anchor + ')'
                if c != rp2 and exists(c):
                    stats['old_base'] += 1
                    return label + '(' + posixpath.relpath(c, base) + anchor + ')'
        # 5) basename 唯一兜底
        bn = unquote(pathpart.split('/')[-1])
        if bn in name_index:
            stats['basename'] += 1
            return label + '(' + posixpath.relpath(name_index[bn][0], base) + anchor + ')'
        stats['broken'] += 1
        still_broken.append((p, target))
        return m.group(0)

    t = LINK_RE.sub(repl, t)
    if t != orig:
        write(p, t)

print('链接修复统计:', dict(stats))
print('仍断链 %d 条:' % len(still_broken))
for p, tgt in still_broken[:40]:
    print('   %s -> %s' % (p, tgt))
json.dump(still_broken, open(HERE + '/_v4_broken2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
