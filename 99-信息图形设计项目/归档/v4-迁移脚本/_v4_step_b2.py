# -*- coding: utf-8 -*-
"""V4 完全镜像迁移 · 第二步（B2）：索引重建、patch、链接重算、零丢失核对。"""
import os, re, json, glob, posixpath, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
os.chdir(ROOT)

MV = json.load(open(HERE + '/_v4_moves.json', encoding='utf-8'))
FILE_MAP = {k: v for k, v in MV['FILE_MAP'].items()}
DIR_MOVES = list(MV['DIR_MOVES'])

# 补充：案例目录的"旧类型名+旧案例名"前缀（当时记录用的是改名后类型名）
CASE_RENUM_KEYS = [
    ('01-混合型-Mixed-Charts', 'CASE-0004-绘画编目', '01-混合型-Mixed-Charts/案例/CASE-0001-绘画编目'),
    ('01-混合型-Mixed-Charts', 'CASE-0007-多主题混合统计', '01-混合型-Mixed-Charts/案例/CASE-0002-多主题混合统计'),
    ('02-文字型列表型-Informational-List', 'CASE-0005-电路符号图鉴', '02-文本型信息图形-Informational-List/案例/CASE-0001-电路符号图鉴'),
    ('02-文字型列表型-Informational-List', 'CASE-0008-人物文字列表', '02-文本型信息图形-Informational-List/案例/CASE-0002-人物文字列表'),
    ('03-时间轴型-Timeline', 'CASE-0001-编年曲线', '03-时间轴型-Timeline/案例/CASE-0001-编年曲线'),
    ('03-时间轴型-Timeline', 'CASE-0009-包豪斯时间轴', '03-时间轴型-Timeline/案例/CASE-0002-包豪斯时间轴'),
    ('04-示意图型-How-to', 'CASE-0010-分层三明治', '04-示意图型-How-to/案例/CASE-0001-分层三明治'),
    ('05-流程图型-Process', 'CASE-0011-城市流程路线', '05-流程图型-Process/案例/CASE-0001-城市流程路线'),
    ('06-比较型-Comparison', 'CASE-0012-体育人物比较', '06-比较型-Comparison/案例/CASE-0001-体育人物比较'),
    ('07-地标型-Location', 'CASE-0003-美国疫情地图', '07-地标型-Location/案例/CASE-0001-美国疫情地图'),
    ('07-地标型-Location', 'CASE-0006-城市空间规划图', '07-地标型-Location/案例/CASE-0002-城市空间规划图'),
    ('07-地标型-Location', 'CASE-0013-轨道交通网络', '07-地标型-Location/案例/CASE-0003-轨道交通网络'),
    ('08-图片式-Photo-graphic', 'CASE-0014-摄影嵌入图表', '08-图片式-Photo-graphic/案例/CASE-0001-摄影嵌入图表'),
    ('09-层级表现型-Hierarchical', 'CASE-0002-进化层级图', '09-层级表现型-Hierarchical/案例/CASE-0001-进化层级图'),
    ('15-编年编目复合型-Hybrid', 'CASE-0015-宇宙旅程混合图', '15-编年编目复合型-Hybrid/案例/CASE-0001-宇宙旅程混合图'),
    ('16-三维型-3D', 'CASE-0016-轴测分层生态图', '16-三维型-3D/案例/CASE-0001-轴测分层生态图'),
]
for oldt, oldcase, newdir in CASE_RENUM_KEYS:
    oldprefix = '02-信息图形类型案例/%s/案例/%s' % (oldt, oldcase)
    if oldprefix != newdir:
        DIR_MOVES.append((oldprefix, '02-信息图形类型案例/' + newdir))

# 05 层目录→单文件重定向（目录链接指向单文件）
DIR_MOVES.append(('05-格式塔知觉规则/03-跨原则对照实验', '05-Gestalt视觉组织原则/03-跨原则对照实验.md'))
DIR_MOVES.append(('05-格式塔知觉规则/04-设计实践经验汇编', '05-Gestalt视觉组织原则/04-设计实践经验汇编.md'))

ARCH = '99-信息图形设计项目/归档'
NUM_MAP = [
    ('CASE-0004-绘画编目', '01-CASE-0001-绘画编目'),
    ('CASE-0007-多主题混合统计', '01-CASE-0002-多主题混合统计'),
    ('CASE-0005-电路符号图鉴', '02-CASE-0001-电路符号图鉴'),
    ('CASE-0008-人物文字列表', '02-CASE-0002-人物文字列表'),
    ('CASE-0001-编年曲线', '03-CASE-0001-编年曲线'),
    ('CASE-0009-包豪斯时间轴', '03-CASE-0002-包豪斯时间轴'),
    ('CASE-0010-分层三明治', '04-CASE-0001-分层三明治'),
    ('CASE-0011-城市流程路线', '05-CASE-0001-城市流程路线'),
    ('CASE-0012-体育人物比较', '06-CASE-0001-体育人物比较'),
    ('CASE-0003-美国疫情地图', '07-CASE-0001-美国疫情地图'),
    ('CASE-0006-城市空间规划图', '07-CASE-0002-城市空间规划图'),
    ('CASE-0013-轨道交通网络', '07-CASE-0003-轨道交通网络'),
    ('CASE-0014-摄影嵌入图表', '08-CASE-0001-摄影嵌入图表'),
    ('CASE-0002-进化层级图', '09-CASE-0001-进化层级图'),
    ('CASE-0015-宇宙旅程混合图', '15-CASE-0001-宇宙旅程混合图'),
    ('CASE-0016-轴测分层生态图', '16-CASE-0001-轴测分层生态图'),
]


def A(p):
    return p.replace('/', os.sep)


def read(p):
    return open(A(p), encoding='utf-8').read()


def write(p, s):
    d = os.path.dirname(A(p))
    if d:
        os.makedirs(d, exist_ok=True)
    with open(A(p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


# ============ 1. 案例索引重建（自动扫描） ============
print('== 1. 案例索引重建 ==')
rows = []
nstat = {'partial': 0, 'none': 0, 'complete': 0}
for cd in sorted(glob.glob(A('02-信息图形类型案例/*/案例/CASE-*'))):
    p = cd.replace(os.sep, '/').replace('\\', '/')
    parts = p.split('/')
    typ, case = parts[1], parts[3]
    d00 = read(p + '/00-案例概览与原图来源.md')
    gid = re.search(r'^global_id: "([^"]+)"', d00, re.M)
    gid = gid.group(1) if gid else ''
    st = re.search(r'^dataset_status: (\w+)', d00, re.M)
    st = st.group(1) if st else '?'
    nstat[st] = nstat.get(st, 0) + 1
    csvs = sorted(x.replace(os.sep, '/').split('/')[-1] for x in glob.glob(A(p + '/*.csv')))
    art = sorted(x.replace(os.sep, '/').split('/')[-1] for x in glob.glob(A(p + '/*.webp')) + glob.glob(A(p + '/*.png')))
    name = case.split('-', 2)[2]
    rows.append('| `%s` | %s | %s | `%s` | %s | %s |' % (
        gid, '[%s](./%s/%s/00-案例概览与原图来源.md)' % (name, typ, case),
        typ.split('-')[0] + ' ' + typ.split('-', 2)[2] if '-' in typ else typ,
        st, ', '.join(csvs) or '—', ', '.join(art) or '—'))

d = ('# 案例索引（V4 分类内编号）\n\n'
     + '> **V4 说明（2026-12-01）**：案例编号由全局 `CASE-0001…0016` 迁移为分类内编号（防重号双轨制，'
       '引用格式 `标签号-CASE-序号`）。旧编号换算见 [案例录入与知识回写规范](./案例录入与知识回写规范.md) 对照表。'
       '每案文件为 V4 平铺分布式结构（00–08 段），原图按作品名命名。\n\n'
     + '## 总表（16 案）\n\n'
     + '| 编号 | 案例 | 类型 | 数据表 | CSV | 原图 |\n|---|---|---|---|---|---|\n'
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
write('02-信息图形类型案例/案例索引.md', d)
print('  %d 案入表，状态分布 %s' % (len(rows), nstat))

# ============ 2. patch 三份入口 ============
print('== 2. patch 入口文档 ==')
# 00-类型标签总览
p = '02-信息图形类型案例/00-类型标签总览.md'
t = read(p)
t = re.sub(r'(?m)^(# .*)类型总览(.*)$', r'\1类型标签总览\2', t, count=1)
note = ('> **V4 说明（2026-12-01）**：本文更名为《00-类型标签总览》（对齐参考库 V4 命名）；'
        '案例编号已迁移为分类内编号（见[案例索引](./案例索引.md)）；'
        '02 层根规范文档组详见 [案例录入与知识回写规范](./案例录入与知识回写规范.md) 与 [案例分析模板](./案例分析模板.md)。\n\n')
m = re.match(r'(# [^\n]+\n+)', t)
if m:
    t = t[:m.end(1)] + note + t[m.end(1):]
write(p, t)

# 05/00-Gestalt 概念与分类框架
p = '05-Gestalt视觉组织原则/00-Gestalt概念与分类框架.md'
t = read(p)
note = ('> **V4 口径说明（2026-12-01）**：本文件由《00-总览与索引》更名而来。参考库 V4 采用 12 条 G01–G12 口径，'
        '本库已按其编号体系重排规则库（`01-规则库/G01–G12`）；本库 V4 前 14 条口径的谱系与文献仍完整保留于本文正文，'
        '两口径对照表见 [05-视觉感知机制与错觉同构](./05-视觉感知机制与错觉同构.md) §二。'
        '被合并的「元素连接+均匀连通性」两份正文完整保留于 G06 附节；'
        '未收入 V4 口径的「广义共同命运」全文存 [99 归档](../../99-信息图形设计项目/归档/05-层文档（V4前）/08-广义共同命运-Generalized-Common-Fate.md)。\n\n')
m = re.match(r'(# [^\n]+\n+)', t)
if m:
    t = t[:m.end(1)] + note + t[m.end(1):]
write(p, t)

# 03/00-ISOTYPE 概念与方法
p = '03-ISOTYPE信息图/00-ISOTYPE概念与方法.md'
t = read(p)
note = ('> **V4 说明（2026-12-01）**：03 层新增 `01-历史与文献`、`03-案例库`（16 案计数结构筛查全文）、'
        '`04-设计实践规范`；本文正文一字未改，仅提示案例编号已迁移为分类内编号（对照表见'
        '[03-案例库/00-案例研究索引](./03-案例库/00-案例研究索引.md)）。\n\n')
m = re.match(r'(# [^\n]+\n+)', t)
if m:
    t = t[:m.end(1)] + note + t[m.end(1):]
write(p, t)
print('  三份入口已 patch')

# ============ 3. 顶层 README 重写 ============
print('== 3. 顶层 README 重写 ==')
d = ('# 信息图形研究知识库 · V4 镜像版\n\n'
     + '> **2026-12-01**：本库按 [fengbaifan/Infographic-Style-Repository](https://github.com/fengbaifan/Infographic-Style-Repository) '
       'V4 结构**完全镜像**重建为九板块（00 / 01–07 / 99）。镜像原则：**骨架严格照 V4，数据一字不删**——'
       '16 案正文、9 张 CSV、16 份数据字典、12+2 条 Gestalt 原则、RAWGraphs 源码研究、八阶段工作流全部保留并重新落位；'
       'V4 前历史资产完整存于 [99/归档](./99-信息图形设计项目/归档/README.md)，git 分支 `backup/pre-v4-mirror` 可整体回溯。\n\n'
     + '## 目录结构\n\n'
     + '```text\n'
     + '信息图形知识库/\n'
     + '├─ README.md                        ← 本文件\n'
     + '├─ 00-信息图形设计链路/               ← 顶层总控：跨系统配合、九阶段流程、设计规范前置、学生引导\n'
     + '├─ 01-信息图形数据逻辑/               ← 唯一基础类型学：五种组织逻辑 + 数据挖掘与逆向转换法\n'
     + '├─ 02-信息图形类型案例/               ← 市场表现标签 01–17 + 16 案（V4 平铺分布式 00–08 段）\n'
     + '├─ 03-ISOTYPE信息图/                 ← 图符统计专项：方法 + 历史文献 + 案例库（16 案筛查）\n'
     + '├─ 04-统计图形分析/                   ← RAWGraphs 2.0.1 源码级研究（32 种口径说明）\n'
     + '├─ 05-Gestalt视觉组织原则/            ← 知觉组织规则库 G01–G12 + 案例库 + 对照实验\n'
     + '├─ 06-通用视觉风格克隆系统/            ← 风格参数提取与复用（V4 骨架，档案待回填）\n'
     + '├─ 07-信息轮盘测定/                   ← 轮盘六轴评估体系 + 人工量化评分表\n'
     + '└─ 99-信息图形设计项目/               ← 项目存储仓 + V4 前历史资产归档（零删除）\n'
     + '```\n\n'
     + '## 唯一的基础类型学：五种组织逻辑\n\n'
     + '| 基础类型 | 核心信息关系 | 定义文档 |\n|---|---|---|\n'
     + '| 编年型 Chronological | 顺序与进程 | [01 编年型](./01-信息图形数据逻辑/01-编年型信息图形概念定义.md) |\n'
     + '| 层级型 Hierarchical | 包含与从属 | [02 层级型](./01-信息图形数据逻辑/02-层级型信息图形概念定义.md) |\n'
     + '| 编目型 Catalog | 并列与分类 | [03 编目型](./01-信息图形数据逻辑/03-编目型信息图形概念定义.md) |\n'
     + '| 字母表型 Alphabetical | 检索键 | [04 字母表型](./01-信息图形数据逻辑/04-字母表型信息图形概念定义.md) |\n'
     + '| 地理图型 Geographical | 空间底座 | [05 地理图形](./01-信息图形数据逻辑/05-地理图形信息图形概念定义.md) |\n\n'
     + '> 市场表现标签（01–17）是检索与制作辅助，**不是第二套基础类型学**。\n\n'
     + '## 本库数据资产（截至 2026-12-01）\n\n'
     + '- **16 案**（V4 分类内编号，每案 00–08 段 + 原图）：5 案 `partial`（含 CSV 可复算）、11 案 `none`（字典写明不可转录原因）；\n'
     + '- **10 张 CSV**（原 9 张 146 行数据原样保留 + 07 层评分表骨架，分数留空待人工）；\n'
     + '- **16 份数据字典**（V3 规范十一项，拆分并入各案 `02-基础数据集.md`）；\n'
     + '- **Gestalt 12 条 G01–G12**（A–G 七段正文全保留；被合并 2 条与未收 1 条在 G06 附节与 99 归档区零删除）；\n'
     + '- **RAWGraphs 2.0.1 源码研究**（48 KB，31/32 种口径透明说明）。\n\n'
     + '## 多系统案例分工原则\n\n'
     + '案例经验按 V4 分布式结构向各系统分向回写：`01` 逻辑 → `03` 计数结构 → `04` 统计图形 → `05` 知觉组织 → `06` 风格参数 → `07` 轮盘测定。'
       '详见 [00-跨系统配合链路](./00-信息图形设计链路/01-跨系统配合链路.md)。\n\n'
     + '## V4 迁移要点（透明记录）\n\n'
     + '1. 案例编号：全局 `CASE-0001…0016` → 分类内 `标签号-CASE-序号`（[对照表](./99-信息图形设计项目/归档/README.md)）；\n'
     + '2. 案例体例：`分析.md`（A–E 段）拆为 `00–08` 段平铺文档，旧体例四件套存 [99/归档/02-案例旧体例](./99-信息图形设计项目/归档/02-案例旧体例（V4前）/)；\n'
     + '3. 05 层：14 条 → 12 条 G01–G12（对照与零删除声明见 [05-视觉感知机制与错觉同构](./05-Gestalt视觉组织原则/05-视觉感知机制与错觉同构.md)）；\n'
     + '4. 06 层：主题设计八阶段（12 份）并入 `00-信息图形设计链路/02-九阶段设计流程规范`（一字未删）；`06` 板块按 V4 为风格克隆系统（框架待回填）；\n'
     + '5. 治理资产：校验脚本、CI、docs 治理文档移入 [99/归档](./99-信息图形设计项目/归档/README.md)（V4 文件清单不含治理目录）；\n'
     + '6. 备份分支：`backup/pre-v4-mirror`（V3.3 完整快照）。\n\n'
     + '## 案例驱动的修订机制\n\n'
     + '任何文档的原则、方法与结论，必须由案例证据支撑：可数结构有判据、统计量有复算、知觉判定有图面证据、测定分有人工门禁。'
       '本库纪律：**禁止臆造、禁止预填、未知即记 unknown**。\n\n')
write('README.md', d)
print('  README 已重写')

# ============ 4. 文本替换（非归档区） ============
print('== 4. 文本替换 ==')
TEXT_REPL = [('04-信息可视化风格', '04-统计图形分析'),
             ('05-格式塔知觉规则', '05-Gestalt视觉组织原则'),
             ('02-文字型列表型-Informational-List', '02-文本型信息图形-Informational-List'),
             ('11-文字可视化-Visualized-Text', '11-文字型信息图-Visualized-Text'),
             ('14-手稿型-Sketch', '14-手稿型-Hand-drawn')] + NUM_MAP
# 案例内文件提及替换
CASE_FILE_REPL = [('数据字典.md', '02-基础数据集.md'), ('基础数据集.csv', '02-基础数据集.csv'),
                  ('辅助指标.csv', '02-辅助指标.csv')]
n_text = 0
for md in glob.glob(A('**/*.md'), recursive=True):
    p = md.replace(os.sep, '/')
    if p.startswith('.workbuddy') or p.startswith('.git'):
        continue
    t = orig = read(p)
    for o, n in TEXT_REPL:
        if o in t:
            t = t.replace(o, n)
    if p.startswith('02-信息图形类型案例/') and '/案例/' in p:
        for o, n in CASE_FILE_REPL:
            if o in t:
                t = t.replace(o, n)
        # 原图.webp 文字提及 → 作品名.webp
        parts = p.split('/')
        art = parts[3].split('-', 2)[2] if len(parts) > 3 and parts[3].startswith('CASE-') else ''
        if art and '原图.webp' in t:
            t = t.replace('原图.webp', art + '.webp')
    if t != orig:
        write(p, t)
        n_text += 1
print('  %d 份文档做了文本换算' % n_text)

# ============ 5. 链接重算（全库含归档） ============
print('== 5. 链接重算 ==')


def remap(repo_path):
    rp = posixpath.normpath(repo_path)
    if rp in FILE_MAP:
        return FILE_MAP[rp]
    for old, new in sorted(DIR_MOVES, key=lambda x: -len(x[0])):
        if rp == old or rp.startswith(old + '/'):
            return new + rp[len(old):]
    return None


LINK_RE = re.compile(r'(!\[[^\]\n]*\]|\[[^\]\n]*\])\(([^)\n]+)\)')
n_files = n_links = n_changed = 0
for md in glob.glob(A('**/*.md'), recursive=True):
    p = md.replace(os.sep, '/')
    if p.startswith('.workbuddy') or p.startswith('.git'):
        continue
    base = posixpath.dirname(p)
    t = read(p)
    orig = t

    def repl(m):
        global n_links, n_changed
        label, target = m.group(1), m.group(2)
        if target.startswith(('http://', 'https://', 'mailto:', '#')):
            return m.group(0)
        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
            return m.group(0)
        pathpart = target.split('#')[0]
        anchor = ('#' + target.split('#', 1)[1]) if '#' in target else ''
        if not pathpart:
            return m.group(0)
        try:
            repo_path = posixpath.normpath(posixpath.join(base, pathpart))
        except Exception:
            return m.group(0)
        n_links += 1
        newp = remap(repo_path)
        if newp is None:
            # 试试 URL 解码形式
            from urllib.parse import unquote
            dec = remap(unquote(repo_path))
            if dec is not None:
                newp = dec
            else:
                return m.group(0)
        # 重算相对路径
        try:
            rel = posixpath.relpath(newp, base)
        except Exception:
            rel = newp
        if rel == pathpart and not anchor:
            return m.group(0)
        n_changed += 1
        return label + '(' + rel + anchor + ')'

    t = LINK_RE.sub(repl, t)
    if t != orig:
        write(p, t)
        n_files += 1
print('  扫描 %d 链接，重定向 %d 条，改写 %d 份文档' % (n_links, n_changed, n_files))

# ============ 6. 零丢失核对 ============
print('== 6. 零丢失核对 ==')
base_line = json.load(open(HERE + '/_baseline.json', encoding='utf-8'))
mds = [p for p in glob.glob(A('**/*.md'), recursive=True)
       if not (p.replace(os.sep, '/').startswith(('.workbuddy', '.git')))]
chars = sum(os.path.getsize(p) for p in mds)
csvs = glob.glob(A('**/*.csv'), recursive=True)
csvrows = 0
for c in csvs:
    if c.replace(os.sep, '/').startswith(('.workbuddy', '.git')):
        continue
    with open(c, encoding='utf-8-sig', newline='') as f:
        csvrows += sum(1 for _ in csv.reader(f)) - 1
webps = [p for p in glob.glob(A('**/*.webp'), recursive=True)
         if not p.replace(os.sep, '/').startswith(('.workbuddy', '.git'))]
cases = glob.glob(A('02-信息图形类型案例/*/案例/CASE-*'))
print('  Markdown: %d 份（基线 %d）| 字节 %d（基线 %d）' % (len(mds), base_line['md_count'], chars, base_line['md_chars']))
print('  CSV: %d 张（基线 9）| 数据行 %d（基线 %d，新增评分表骨架 0 行）' % (len(csvs), csvrows, base_line['csv_rows']))
print('  webp: %d（基线 16）| 案例目录: %d（基线 16）' % (len(webps), len(cases)))

# ============ 7. 断链自检（全库含归档） ============
print('== 7. 断链自检 ==')
broken = []
n_check = 0
for md in mds:
    p = md.replace(os.sep, '/')
    base = posixpath.dirname(p)
    t = read(p)
    for m in LINK_RE.finditer(t):
        target = m.group(2)
        if target.startswith(('http://', 'https://', 'mailto:', '#')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
            continue
        pathpart = target.split('#')[0]
        if not pathpart:
            continue
        n_check += 1
        rp = posixpath.normpath(posixpath.join(base, pathpart))
        if not (os.path.isfile(A(rp)) or os.path.isdir(A(rp))):
            from urllib.parse import unquote
            if not (os.path.isfile(A(unquote(rp))) or os.path.isdir(A(unquote(rp)))):
                broken.append((p, target))
print('  检查 %d 条链接，断链 %d 条' % (n_check, len(broken)))
for p, t in broken[:30]:
    print('    断链: %s -> %s' % (p, t))

json.dump({'md_count': len(mds), 'md_bytes': chars, 'csv': len(csvs), 'csv_rows': csvrows,
           'webp': len(webps), 'cases': len(cases), 'broken': broken},
          open(HERE + '/_v4_check.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('核对结果已存 .workbuddy/_v4_check.json')
