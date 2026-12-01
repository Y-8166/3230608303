# -*- coding: utf-8 -*-
"""V4 迁移 · 第三步增强（C2）：归一污染链接 + 案例映射 + 多基准 + 后缀兜底 + 重生成案例索引。"""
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
# (tag, num) -> (newtype, newcase)
CASE_BY_TAGNUM = {}
CASE_BY_OLD = {}
for o, c, n in CASE_KEYS:
    nt = TYPE_RENAME.get(o, o)
    CASE_BY_TAGNUM[(nt.split('-')[0], n.split('-')[1])] = (nt, n)
    CASE_BY_OLD[(o, c)] = (nt, n)

SWAPS = [('05-Gestalt视觉组织原则', '05-格式塔知觉规则'),
         ('04-统计图形分析', '04-信息可视化风格')] \
        + [(v, k) for k, v in TYPE_RENAME.items()] \
        + [('02-信息图形类型案例/%s/案例/%s' % (TYPE_RENAME.get(o, o), n),
            '02-信息图形类型案例/%s/案例/%s' % (o, c)) for o, c, n in CASE_KEYS]

CASE_LOCAL = {
    '分析.md': '00-案例概览与原图来源.md', 'README.md': '00-案例概览与原图来源.md',
    '原图来源.md': '00-案例概览与原图来源.md', '数据字典.md': '02-基础数据集.md',
    '基础数据集.csv': '02-基础数据集.csv', '辅助指标.csv': '02-辅助指标.csv',
}

OLD_BASES = {
    '00-信息图形设计链路/02-九阶段设计流程规范.md': ['06-主题信息图形设计'],
    '00-信息图形设计链路/03-设计规范与数字资产前置原则.md': ['02-信息图形类型案例'],
    '02-信息图形类型案例/案例录入与知识回写规范.md': ['02-信息图形类型案例'],
    '03-ISOTYPE信息图/01-历史与文献.md': ['03-ISOTYPE信息图'],
    '03-ISOTYPE信息图/03-案例库/00-案例研究索引.md': ['02-信息图形类型案例'],
    '03-ISOTYPE信息图/04-设计实践规范.md': ['03-ISOTYPE信息图'],
    '04-统计图形分析/00-统计图形分析说明.md': ['04-信息可视化风格'],
    '04-统计图形分析/01-统计图形数据模型与编码机制.md': ['04-统计图形分析'],
    '04-统计图形分析/03-统计图形实战应用与变体汇编.md': ['04-统计图形分析'],
    '07-信息轮盘测定/00-信息轮盘概念与评估体系.md': ['02-信息图形类型案例'],
    '07-信息轮盘测定/01-信息轮盘测定表与诊断模板.md': ['02-信息图形类型案例'],
}
STAGES = ['01-前期调研', '02-主题内容分析', '03-数据搜集', '04-基础数据集构建',
          '05-叙事框架搭建', '06-视觉编码', '07-信息轮盘测试', '08-设计实施']
for s in STAGES:
    OLD_BASES['00-信息图形设计链路/02-九阶段设计流程规范.md'].append('06-主题信息图形设计/' + s)
for s in ['01-公用数据集', '02-文本文献', '03-自建数据集']:
    OLD_BASES['00-信息图形设计链路/02-九阶段设计流程规范.md'].append('06-主题信息图形设计/03-数据搜集/' + s)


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


def old_bases_of(p):
    if p in OLD_BASES:
        return OLD_BASES[p]
    SPECIAL = {
        '05-Gestalt视觉组织原则/03-跨原则对照实验.md': ['05-格式塔知觉规则/03-跨原则对照实验'],
        '05-Gestalt视觉组织原则/04-设计实践经验汇编.md': ['05-格式塔知觉规则/04-设计实践经验汇编'],
        '05-Gestalt视觉组织原则/02-案例库/00-案例库索引.md': ['05-格式塔知觉规则/02-案例库'],
        ARCH + '/05-层文档（V4前）/05-参考文献.md': ['05-格式塔知觉规则/05-参考文献'],
        ARCH + '/05-层文档（V4前）/08-广义共同命运-Generalized-Common-Fate.md': ['05-格式塔知觉规则/01-规则库'],
        ARCH + '/05-层文档（V4前）/12-均匀连通性-Uniform-Connectedness.md': ['05-格式塔知觉规则/01-规则库'],
    }
    if p in SPECIAL:
        return SPECIAL[p]
    if p.startswith(ARCH + '/06-主题信息图形设计（V4前）/'):
        rest = p[len(ARCH + '/06-主题信息图形设计（V4前）/'):]
        segs = rest.split('/')
        return ['06-主题信息图形设计/' + '/'.join(segs[:-1]), '06-主题信息图形设计',
                '06-主题信息图形设计/03-数据搜集/' + (segs[-2] if len(segs) > 2 else '')]
    if p.startswith(ARCH + '/02-案例旧体例（V4前）/'):
        parts = p[len(ARCH + '/02-案例旧体例（V4前）/'):].split('/')
        if len(parts) >= 3:
            newt, newcase = parts[0], parts[1]
            for o, c, n in CASE_KEYS:
                if TYPE_RENAME.get(o, o) == newt and n == newcase:
                    return ['02-信息图形类型案例/%s/案例/%s' % (o, c)]
    for a, b in [(ARCH + '/02-层规范（V4前）', '02-信息图形类型案例'),
                 (ARCH + '/06-主题信息图形设计（V4前）', '06-主题信息图形设计'),
                 (ARCH + '/docs', 'docs'), (ARCH + '/scripts', 'scripts'),
                 (ARCH + '/github-workflows', '.github/workflows'),
                 (ARCH + '/05-层文档（V4前）', '05-格式塔知觉规则'),
                 (ARCH + '/04-层文档（V4前）', '04-信息可视化风格')]:
        if p.startswith(a + '/'):
            return [b]
    if p == ARCH + '/顶层README（V3.3）.md':
        return ['.']
    if p == ARCH + '/01-层README（V4前）.md':
        return ['01-信息图形数据逻辑']
    if p == ARCH + '/03-层README（V4前）.md':
        return ['03-ISOTYPE信息图']
    return []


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


# 全库文件索引（后缀兜底用）
ALL_FILES = []
for p in glob.glob(A('**/*'), recursive=True):
    q = p.replace(os.sep, '/')
    if q.startswith(('.workbuddy', '.git/')):
        continue
    if os.path.isfile(A(q)):
        ALL_FILES.append(q)
NAME_INDEX = collections.defaultdict(list)
for q in ALL_FILES:
    NAME_INDEX[q.split('/')[-1]].append(q)
NAME_INDEX = {k: v for k, v in NAME_INDEX.items() if len(v) == 1}


def suffix_hit(pathpart):
    """用链接尾部 2–4 段在全库找唯一结尾匹配。"""
    segs = [s for s in unquote(pathpart).split('/') if s and s != '..' and s != '.']
    for k in (4, 3, 2):
        if len(segs) >= k:
            suf = '/'.join(segs[-k:])
            hits = [q for q in ALL_FILES if q.endswith('/' + suf) or q == suf]
            if len(hits) == 1:
                return hits[0]
    return None


def case_hit(pathpart):
    """案例目录污染归一 + (tag,num)/旧编号 → 真实案例目录 + 文件名映射。"""
    segs = unquote(pathpart).split('/')
    for i, s in enumerate(segs):
        nt = nc = None
        m = re.search(r'(\d{2})-CASE-(\d{4})-(.+)$', s)
        if m:
            nt, nc = CASE_BY_TAGNUM.get((m.group(1), m.group(2)), (None, None))
        elif s.startswith('CASE-'):
            for (o, c), (a, b) in CASE_BY_OLD.items():
                if c == s:
                    nt, nc = a, b
                    break
        if not nt:
            continue
        # 文件名在段之后
        fname = segs[i + 1] if i + 1 < len(segs) else ''
        if fname in CASE_LOCAL:
            fname = CASE_LOCAL[fname]
        elif fname == '原图.webp':
            d = '02-信息图形类型案例/%s/案例/%s' % (nt, nc)
            if exists(d):
                ws = [x for x in os.listdir(A(d)) if x.endswith(('.webp', '.png'))]
                fname = ws[0] if len(ws) == 1 else ''
        if not fname:
            continue
        cand = '02-信息图形类型案例/%s/案例/%s/%s' % (nt, nc, fname)
        if exists(cand):
            return cand
    return None


LINK_RE = re.compile(r'(!\[[^\]\n]*\]|\[[^\]\n]*\])\(([^)\n]+)\)')
stats = collections.Counter()
still = []
for md in glob.glob(A('**/*.md'), recursive=True):
    p = md.replace(os.sep, '/')
    if p.startswith(('.workbuddy', '.git')):
        continue
    base = posixpath.dirname(p)
    obs = old_bases_of(p)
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
        if exists(rp) or exists(unquote(rp)):
            stats['ok_cur'] += 1
            return m.group(0)
        for c in variants(rp):
            mm = remap(c)
            if mm and (exists(mm) or exists(unquote(mm))):
                stats['swap'] += 1
                return label + '(' + posixpath.relpath(mm, base) + anchor + ')'
            if c != rp and exists(c):
                stats['swap_self'] += 1
                return label + '(' + posixpath.relpath(c, base) + anchor + ')'
        hit = case_hit(pathpart)
        if hit:
            stats['case_map'] += 1
            return label + '(' + posixpath.relpath(hit, base) + anchor + ')'
        for ob in obs:
            rp2 = posixpath.normpath(posixpath.join(ob, pathpart))
            if exists(rp2) or exists(unquote(rp2)):
                stats['old_base'] += 1
                return label + '(' + posixpath.relpath(rp2, base) + anchor + ')'
            for c in variants(rp2):
                mm = remap(c)
                if mm and (exists(mm) or exists(unquote(mm))):
                    stats['old_base'] += 1
                    return label + '(' + posixpath.relpath(mm, base) + anchor + ')'
                if c != rp2 and exists(c):
                    stats['old_base'] += 1
                    return label + '(' + posixpath.relpath(c, base) + anchor + ')'
        sf = suffix_hit(pathpart)
        if sf:
            stats['suffix'] += 1
            return label + '(' + posixpath.relpath(sf, base) + anchor + ')'
        bn = unquote(pathpart.split('/')[-1])
        if bn in NAME_INDEX:
            stats['basename'] += 1
            return label + '(' + posixpath.relpath(NAME_INDEX[bn][0], base) + anchor + ')'
        stats['broken'] += 1
        still.append((p, target))
        return m.group(0)

    t = LINK_RE.sub(repl, t)
    if t != orig:
        write(p, t)

print('C2 修复统计:', dict(stats))
print('仍断链 %d 条' % len(still))
c = collections.Counter(p for p, _ in still)
for p, n in c.most_common(12):
    print('  %4d  %s' % (n, p))
for p, tgt in still[:25]:
    print('     %s -> %s' % (p, tgt))
json.dump(still, open(HERE + '/_v4_broken3.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ============ 重生成案例索引（修复 案例/ 层级） ============
rows = []
nstat = collections.Counter()
for cd in sorted(glob.glob(A('02-信息图形类型案例/*/案例/CASE-*'))):
    p = cd.replace(os.sep, '/')
    parts = p.split('/')
    typ, case = parts[1], parts[3]
    d00 = read(p + '/00-案例概览与原图来源.md')
    gid = re.search(r'^global_id: "([^"]+)"', d00, re.M)
    gid = gid.group(1) if gid else ''
    st = re.search(r'^dataset_status: (\w+)', d00, re.M)
    st = st.group(1) if st else '?'
    nstat[st] += 1
    csvs = sorted(x.replace(os.sep, '/').split('/')[-1] for x in glob.glob(A(p + '/*.csv')))
    art = sorted(x.replace(os.sep, '/').split('/')[-1] for x in glob.glob(A(p + '/*.webp')) + glob.glob(A(p + '/*.png')))
    name = case.split('-', 2)[2]
    rows.append('| `%s` | [%s](./%s/案例/%s/00-案例概览与原图来源.md) | %s | `%s` | %s |' % (
        gid, name, typ, case, typ.split('-')[0] + ' ' + (typ.split('-', 2)[2] if '-' in typ else typ),
        st, ', '.join(csvs) or '—'))
idx = ('# 案例索引（V4 分类内编号）\n\n'
       + '> **V4 说明（2026-12-01）**：案例编号由全局 `CASE-0001…0016` 迁移为分类内编号（防重号双轨制，'
         '引用格式 `标签号-CASE-序号`）。旧编号换算见 [案例录入与知识回写规范](./案例录入与知识回写规范.md) 对照表。'
         '每案文件为 V4 平铺分布式结构（00–08 段），原图按作品名命名。\n\n'
       + '## 总表（16 案）\n\n'
       + '| 编号 | 案例 | 类型 | 数据表 | CSV |\n|---|---|---|---|---|\n'
       + '\n'.join(rows) + '\n\n'
       + '## 数据表状态分布\n\n'
       + '- `partial`：%d 案（部分数值可转录，含表与字典）\n' % nstat['partial']
       + '- `none`：%d 案（无可转录数值，字典写明原因与禁止推断清单）\n' % nstat['none']
       + '- `complete`：%d 案（待高清原作或官方数据）\n\n' % nstat['complete']
       + '> `none` 是结论不是缺口——见 [设计规范与数字资产前置原则](../00-信息图形设计链路/03-设计规范与数字资产前置原则.md) §2。\n\n'
       + '## 索引起点\n\n'
       + '- 按类型浏览：[00-类型标签总览](./00-类型标签总览.md)\n'
       + '- 按逻辑浏览：[01-信息图形数据逻辑](../01-信息图形数据逻辑/)\n'
       + '- 计数结构筛查：[03-ISOTYPE信息图/03-案例库](../03-ISOTYPE信息图/03-案例库/00-案例研究索引.md)\n\n')
write('02-信息图形类型案例/案例索引.md', idx)
print('案例索引已重生成（修正 案例/ 层级）')
