# -*- coding: utf-8 -*-
"""V4 完全镜像迁移 · 第一步：结构移动与案例拆分。
产出 .workbuddy/_v4_moves.json（旧路径→新路径映射，供第二步链接重算）。
铁律：零删除——被替换的旧文件一律移入 99-信息图形设计项目/归档/。
"""
import os, re, json, shutil, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
os.chdir(ROOT)

ARCH = '99-信息图形设计项目/归档'
FILE_MAP = {}
DIR_MOVES = []


def A(p):
    return p.replace('/', os.sep)


def makedirs(p):
    d = os.path.dirname(A(p))
    if d:
        os.makedirs(d, exist_ok=True)


def mv(old, new, record=True):
    assert os.path.exists(A(old)), '不存在: ' + old
    makedirs(new)
    shutil.move(A(old), A(new))
    if record:
        FILE_MAP[old] = new


def mv_from(orig_key, cur_path, new_path):
    """实际移动 cur_path→new_path，但映射记录用原始路径 orig_key。"""
    mv(cur_path, new_path, record=False)
    FILE_MAP[orig_key] = new_path


def cp(old, new):
    assert os.path.exists(A(old)), '不存在: ' + old
    makedirs(new)
    shutil.copy2(A(old), A(new))


def mvdir(old, new):
    assert os.path.isdir(A(old)), '目录不存在: ' + old
    makedirs(new)
    os.rename(A(old), A(new))
    DIR_MOVES.append((old, new))


def read(p):
    return open(A(p), encoding='utf-8').read()


def write(p, s):
    makedirs(p)
    with open(A(p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


def rmdir_if_empty(p):
    pa = A(p)
    if os.path.isdir(pa) and not os.listdir(pa):
        os.rmdir(pa)


# ---------------- 映射表 ----------------
TYPE_RENAME = {
    '02-文字型列表型-Informational-List': '02-文本型信息图形-Informational-List',
    '11-文字可视化-Visualized-Text': '11-文字型信息图-Visualized-Text',
    '14-手稿型-Sketch': '14-手稿型-Hand-drawn',
}
CASE_RENUM = {
    ('01-混合型-Mixed-Charts', 'CASE-0004-绘画编目'): 'CASE-0001-绘画编目',
    ('01-混合型-Mixed-Charts', 'CASE-0007-多主题混合统计'): 'CASE-0002-多主题混合统计',
    ('02-文字型列表型-Informational-List', 'CASE-0005-电路符号图鉴'): 'CASE-0001-电路符号图鉴',
    ('02-文字型列表型-Informational-List', 'CASE-0008-人物文字列表'): 'CASE-0002-人物文字列表',
    ('03-时间轴型-Timeline', 'CASE-0001-编年曲线'): 'CASE-0001-编年曲线',
    ('03-时间轴型-Timeline', 'CASE-0009-包豪斯时间轴'): 'CASE-0002-包豪斯时间轴',
    ('04-示意图型-How-to', 'CASE-0010-分层三明治'): 'CASE-0001-分层三明治',
    ('05-流程图型-Process', 'CASE-0011-城市流程路线'): 'CASE-0001-城市流程路线',
    ('06-比较型-Comparison', 'CASE-0012-体育人物比较'): 'CASE-0001-体育人物比较',
    ('07-地标型-Location', 'CASE-0003-美国疫情地图'): 'CASE-0001-美国疫情地图',
    ('07-地标型-Location', 'CASE-0006-城市空间规划图'): 'CASE-0002-城市空间规划图',
    ('07-地标型-Location', 'CASE-0013-轨道交通网络'): 'CASE-0003-轨道交通网络',
    ('08-图片式-Photo-graphic', 'CASE-0014-摄影嵌入图表'): 'CASE-0001-摄影嵌入图表',
    ('09-层级表现型-Hierarchical', 'CASE-0002-进化层级图'): 'CASE-0001-进化层级图',
    ('15-编年编目复合型-Hybrid', 'CASE-0015-宇宙旅程混合图'): 'CASE-0001-宇宙旅程混合图',
    ('16-三维型-3D', 'CASE-0016-轴测分层生态图'): 'CASE-0001-轴测分层生态图',
}
RULE_MAP = [  # 05 层 14 条 → G01–G12
    ('01-接近律-Proximity.md', 'G01-接近律-Proximity.md'),
    ('02-相似律-Similarity.md', 'G02-相似律-Similarity.md'),
    ('04-良好连续律-Good-Continuation.md', 'G03-良好连续律-Good-Continuation.md'),
    ('03-共同命运律-Common-Fate.md', 'G04-共同命运律-Common-Fate.md'),
    ('10-共同区域-Common-Region.md', 'G05-共同区域律-Common-Region.md'),
    ('11-元素连接-Element-Connectedness.md', 'G06-连接律-Connectedness.md'),
    ('09-同步性-Synchrony.md', 'G07-同步律-Synchrony.md'),
    ('05-闭合律-Closure.md', 'G08-闭合律-Closure.md'),
    ('06-对称律-Symmetry.md', 'G09-对称律-Symmetry.md'),
    ('07-平行性-Parallelism.md', 'G10-平行律-Parallelism.md'),
    ('13-图形背景组织-Figure-Ground.md', 'G11-图底关系-Figure-Ground.md'),
    ('14-良好形态原则-Pragnanz.md', 'G12-良好形态原则-Prägnanz.md'),
]

# ---------------- 1. 整层归档 ----------------
print('== 1. 整层归档 ==')
mvdir('06-主题信息图形设计', ARCH + '/06-主题信息图形设计（V4前）')
mvdir('docs', ARCH + '/docs')
mvdir('scripts', ARCH + '/scripts')
mv('.github/workflows/validate-knowledge-base.yml', ARCH + '/github-workflows/validate-knowledge-base.yml')
rmdir_if_empty('.github/workflows')
rmdir_if_empty('.github')
# 06 层 README 的链接重定向：归档后链接指向归档区（mvdir 已覆盖前缀），无需额外

# ---------------- 2. 散装旧文档归档 ----------------
print('== 2. 散装旧文档归档 ==')
arch02 = ARCH + '/02-层规范（V4前）'
for f in ['README.md', '数据表规范.md', '计数结构筛查.md', '设计准则与评价方法.md', '课件来源与分类核验.md', '案例写作规范.md']:
    mv('02-信息图形类型案例/' + f, arch02 + '/' + f)
cp('02-信息图形类型案例/案例分析模板.md', arch02 + '/案例分析模板.md')
cp('02-信息图形类型案例/案例索引.md', arch02 + '/案例索引.md')
cp('README.md', ARCH + '/顶层README（V3.3）.md')
mv('01-信息图形数据逻辑/README.md', ARCH + '/01-层README（V4前）.md')
mv('03-ISOTYPE信息图/README.md', ARCH + '/03-层README（V4前）.md')

arch04 = ARCH + '/04-层文档（V4前）'
mv('04-信息可视化风格/README.md', arch04 + '/README.md')

arch05 = ARCH + '/05-层文档（V4前）'
mv('05-格式塔知觉规则/README.md', arch05 + '/README.md')
mv('05-格式塔知觉规则/99-证据分级与待办.md', arch05 + '/99-证据分级与待办.md')
mv('05-格式塔知觉规则/05-参考文献/README.md', arch05 + '/05-参考文献.md')
rmdir_if_empty('05-格式塔知觉规则/05-参考文献')
mv('05-格式塔知觉规则/01-规则库/08-广义共同命运-Generalized-Common-Fate.md',
   arch05 + '/08-广义共同命运-Generalized-Common-Fate.md')

# ---------------- 3. 顶层目录改名 ----------------
print('== 3. 顶层目录改名 ==')
mvdir('04-信息可视化风格', '04-统计图形分析')
mvdir('05-格式塔知觉规则', '05-Gestalt视觉组织原则')

# ---------------- 4. 04 层文件 ----------------
mv_from('04-信息可视化风格/图表与视觉编码.md',
        '04-统计图形分析/图表与视觉编码.md',
        '04-统计图形分析/02-31种统计图形全目录与选型映射表.md')

# ---------------- 5. 05 层文件 ----------------
print('== 5. 05 层规则库 G01–G12 ==')
G = '05-Gestalt视觉组织原则'
for oldn, newn in RULE_MAP:
    mv_from('05-格式塔知觉规则/01-规则库/' + oldn,
            G + '/01-规则库/' + oldn,
            G + '/01-规则库/' + newn)
# G06 合并原第 12 条（正文完整保留）
g06 = read(G + '/01-规则库/G06-连接律-Connectedness.md')
g12 = read(G + '/01-规则库/12-均匀连通性-Uniform-Connectedness.md')
merged = (g06.rstrip('\n') + '\n\n---\n\n'
          + '<!-- V4 镜像说明：参考库将「元素连接」与「均匀连通性」合并为 G06 连接律。本库两条正文完整保留，原第 12 条全文见下。 -->\n\n'
          + g12)
write(G + '/01-规则库/G06-连接律-Connectedness.md', merged)
mv_from('05-格式塔知觉规则/01-规则库/12-均匀连通性-Uniform-Connectedness.md',
        G + '/01-规则库/12-均匀连通性-Uniform-Connectedness.md',
        ARCH + '/05-层文档（V4前）/12-均匀连通性-Uniform-Connectedness.md')
# 重定向：旧 12 的链接指向 G06（正文所在）
FILE_MAP['05-格式塔知觉规则/01-规则库/12-均匀连通性-Uniform-Connectedness.md'] = \
    G + '/01-规则库/G06-连接律-Connectedness.md'

mv_from('05-格式塔知觉规则/00-总览与索引.md', G + '/00-总览与索引.md', G + '/00-Gestalt概念与分类框架.md')
mv_from('05-格式塔知觉规则/02-案例库/README.md', G + '/02-案例库/README.md', G + '/02-案例库/00-案例库索引.md')
mv_from('05-格式塔知觉规则/03-跨原则对照实验/README.md', G + '/03-跨原则对照实验/README.md', G + '/03-跨原则对照实验.md')
mv_from('05-格式塔知觉规则/04-设计实践经验汇编/README.md', G + '/04-设计实践经验汇编/README.md', G + '/04-设计实践经验汇编.md')
rmdir_if_empty(G + '/03-跨原则对照实验')
rmdir_if_empty(G + '/04-设计实践经验汇编')

# ---------------- 6. 02 层类型改名 ----------------
print('== 6. 02 层类型改名 ==')
for oldt, newt in TYPE_RENAME.items():
    mvdir('02-信息图形类型案例/' + oldt, '02-信息图形类型案例/' + newt)

# ---------------- 7. 16 案重编号 + 拆分 ----------------
print('== 7. 16 案重编号与拆分 ==')
FM_RE = re.compile(r'\A---\s*\n(.*?)\n---\s*\n', re.S)
H2_RE = re.compile(r'^##\s+(.+?)\s*$')
IMG_RE = re.compile(r'!\[[^\]]*\]\((原图\.webp)\)')
FIGSRC_RE = re.compile(r'^\*图源[：:].*\*\s*$', re.M)


def strip_fm(txt):
    m = FM_RE.match(txt)
    if m:
        return m.group(1), txt[m.end():]
    return '', txt


def strip_h1(body):
    lines = body.splitlines()
    if lines and lines[0].startswith('# '):
        # 去掉首个一级标题及其后的空行
        i = 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        return '\n'.join(lines[i:]).strip('\n')
    return body.strip('\n')


def split_h2(body):
    secs, cur, buf = [], None, []
    for line in body.splitlines():
        m = H2_RE.match(line)
        if m:
            if cur is not None:
                secs.append((cur, '\n'.join(buf).strip('\n')))
            cur, buf = m.group(1), []
        else:
            buf.append(line)
    if cur is not None:
        secs.append((cur, '\n'.join(buf).strip('\n')))
    return secs


def route(title):
    m = re.match(r'^([A-E])[\.．、]?\s*', title)
    if m:
        return {'A': 'logic', 'B': 'stat', 'C': 'encode', 'D': 'narr', 'E': 'narr'}[m.group(1)]
    if '可见事实' in title:
        return 'facts'
    if re.match(r'^0\.1', title) or ('数据表' in title and '规范' not in title):
        return 'data'
    if '分类' in title and '核验' in title:
        return 'verify'
    if '修订' in title:
        return 'history'
    if '计数' in title or '统计' in title:
        return 'stat'
    if '视觉编码' in title:
        return 'encode'
    if '架构' in title or '叙事' in title:
        return 'narr'
    if '数据逻辑' in title:
        return 'logic'
    return 'other'


arch_case = ARCH + '/02-案例旧体例（V4前）'
case_stats = []

for (oldt, oldcase), newcase in CASE_RENUM.items():
    newt = TYPE_RENAME.get(oldt, oldt)
    tag = newt.split('-')[0]
    newnum = newcase.split('-')[1]
    artwork = newcase.split('-', 2)[2]
    cur_dir = '02-信息图形类型案例/%s/案例/%s' % (newt, oldcase)
    new_dir = '02-信息图形类型案例/%s/案例/%s' % (newt, newcase)
    orig_prefix = '02-信息图形类型案例/%s/案例/%s' % (oldt, oldcase)
    assert os.path.isdir(A(cur_dir)), '案例目录不存在: ' + cur_dir
    mvdir(cur_dir, new_dir)

    # 读旧文件
    ana_txt = read(new_dir + '/分析.md') if os.path.exists(A(new_dir + '/分析.md')) else ''
    rd_txt = read(new_dir + '/README.md') if os.path.exists(A(new_dir + '/README.md')) else ''
    src_txt = read(new_dir + '/原图来源.md') if os.path.exists(A(new_dir + '/原图来源.md')) else ''
    dict_txt = read(new_dir + '/数据字典.md') if os.path.exists(A(new_dir + '/数据字典.md')) else ''

    fm, body = strip_fm(ana_txt)
    rd_fm, rd_body = strip_fm(rd_txt)
    src_fm, src_body = strip_fm(src_txt)
    dict_fm, dict_body = strip_fm(dict_txt)
    src_body = strip_h1(src_body)

    # 图片与图源行
    img_line = ''
    m = re.search(r'^!\[[^\]]*\]\(原图\.webp\)\s*$', ana_txt + '\n', re.M)
    if m:
        img_line = m.group(0).strip()
    figsrc = ''
    m = FIGSRC_RE.search(body)
    if m:
        figsrc = m.group(0).strip()

    # 分桶
    buckets = {}
    for t, c in split_h2(body):
        r = route(t)
        buckets.setdefault(r, '')
        buckets[r] += ('\n\n## ' + t + '\n\n' + c) if c else ('\n\n## ' + t)

    # front matter 更新
    fm2 = fm
    if fm2:
        fm2 = re.sub(r'(?m)^(image_path:.*)$', 'image_path: "%s.webp"' % artwork, fm2)
        fm2 = fm2.replace('dataset_path: "基础数据集.csv"', 'dataset_path: "02-基础数据集.csv"')
        fm2 = fm2.replace('dataset_path: "辅助指标.csv"', 'dataset_path: "02-辅助指标.csv"')
        fm2 = fm2.replace('dataset_dict: "数据字典.md"', 'dataset_dict: "02-基础数据集.md"')
        fm2 = (fm2.rstrip('\n')
               + '\nglobal_id: "%s-CASE-%s"' % (tag, newnum)
               + '\ncase_folder: "%s"' % newcase
               + '\nv4_note: "2026-12-01 由全局编号迁移为分类内编号（V4 防重号双轨制）"')
        fm_out = '---\n' + fm2 + '\n---\n\n'
    else:
        fm_out = ''

    nav = '> 主档：[00-案例概览与原图来源](./00-案例概览与原图来源.md)｜编号 `%s-CASE-%s`（2026-12-01 由全局编号迁移为分类内编号）\n' % (tag, newnum)
    facts = buckets.get('facts', '')
    # 00 概览
    d00 = fm_out + ('# %s-CASE-%s｜%s：概览与原图来源\n\n' % (tag, newnum, artwork))
    if img_line:
        d00 += img_line.replace('原图.webp', artwork + '.webp') + '\n\n'
    if figsrc:
        d00 += figsrc + '\n\n'
    d00 += '## 基本信息\n\n'
    d00 += '- **全局索引编号**：`%s-CASE-%s`（分类内文件夹：`%s`）\n' % (tag, newnum, newcase)
    d00 += '- **编号迁移**：2026-12-01 由 V4 前全局编号迁移为分类内编号（防重号双轨制）\n\n'
    d00 += '## 类型与方法索引\n\n'
    d00 += '- **01 唯一基础逻辑**：[01-基础逻辑分析](./01-基础逻辑分析.md)\n'
    d00 += '- **02 主表现标签**：[%s｜00-标签说明](../../00-标签说明.md)\n' % newt
    d00 += '- **03 ISOTYPE 方法**：见 [02-基础数据集](./02-基础数据集.md) 的计数结构判定\n'
    d00 += '- **05 Gestalt 组织**：[07-Gestalt分析](./07-Gestalt分析.md)\n'
    d00 += '- **08 信息轮盘测定**：[08-信息轮盘测定](./08-信息轮盘测定.md)\n\n'
    d00 += '## 原图完整性与版权边界\n\n' + (src_body or '（待补：原图来源信息）') + '\n\n'
    d00 += '## 证据边界声明\n\n图面观察事实与推断边界见 [01-基础逻辑分析](./01-基础逻辑分析.md)；不可推断与缺失说明见 [02-基础数据集](./02-基础数据集.md)。\n\n'
    d00 += '## 本案文件目录\n\n'
    d00 += '- [00-案例概览与原图来源.md](./00-案例概览与原图来源.md)\n'
    d00 += '- [01-基础逻辑分析.md](./01-基础逻辑分析.md)\n'
    d00 += '- [02-基础数据集.md](./02-基础数据集.md)\n'
    d00 += '- [03-统计图形分析.md](./03-统计图形分析.md)\n'
    d00 += '- [04-视觉编码分析.md](./04-视觉编码分析.md)\n'
    d00 += '- [05-视觉叙事分析.md](./05-视觉叙事分析.md)\n'
    d00 += '- [07-Gestalt分析.md](./07-Gestalt分析.md)\n'
    d00 += '- [08-信息轮盘测定.md](./08-信息轮盘测定.md)\n\n'
    if rd_body:
        d00 += '## V4 前案例卡片（历史正文完整保留）\n\n' + rd_body.replace('原图.webp', artwork + '.webp') + '\n\n'
    if buckets.get('other'):
        d00 += '## 其他记录（V4 前段落，原样保留）\n\n' + buckets['other'] + '\n\n'
    if buckets.get('history'):
        d00 += buckets['history'] + '\n\n'
    write(new_dir + '/00-案例概览与原图来源.md', d00)

    # 01 基础逻辑
    d01 = '# %s-CASE-%s｜01 基础逻辑分析\n\n' % (tag, newnum) + nav + '\n'
    d01 += (facts + '\n\n' if facts else '')
    d01 += (buckets.get('logic', '') + '\n\n' if buckets.get('logic') else '')
    d01 += (buckets.get('verify', '') + '\n\n' if buckets.get('verify') else '')
    if not (facts or buckets.get('logic') or buckets.get('verify')):
        d01 += '（V4 前分析中未单列本节内容；待按五类逻辑判据补写）\n'
    write(new_dir + '/01-基础逻辑分析.md', d01)

    # 02 基础数据集与数据字典
    d02 = '# %s-CASE-%s｜02 基础数据集与数据字典\n\n' % (tag, newnum) + nav + '\n'
    if buckets.get('data'):
        d02 += buckets['data'] + '\n\n'
    d02 += dict_body + '\n'
    write(new_dir + '/02-基础数据集.md', d02)

    # 03 统计图形
    d03 = '# %s-CASE-%s｜03 统计图形分析\n\n' % (tag, newnum) + nav + '\n'
    d03 += (buckets.get('stat', '') or '（V4 前分析中未单列统计图形节）') + '\n'
    write(new_dir + '/03-统计图形分析.md', d03)

    # 04 视觉编码
    d04 = '# %s-CASE-%s｜04 视觉编码分析\n\n' % (tag, newnum) + nav + '\n'
    d04 += (buckets.get('encode', '') or '（V4 前分析中未单列视觉编码节）') + '\n'
    write(new_dir + '/04-视觉编码分析.md', d04)

    # 05 视觉叙事
    d05 = '# %s-CASE-%s｜05 视觉叙事分析\n\n' % (tag, newnum) + nav + '\n'
    d05 += (buckets.get('narr', '') or '（V4 前分析中未单列叙事节）') + '\n'
    write(new_dir + '/05-视觉叙事分析.md', d05)

    # 07 Gestalt（V4 框架，待核验声明）
    d07 = ('# %s-CASE-%s｜07 Gestalt 视觉组织分析\n\n' % (tag, newnum)
           + '> V4 镜像说明：按参考库模板列为按需文档。本库 V4 前体例未单列知觉组织节，相关线索分布在 [04-视觉编码分析](./04-视觉编码分析.md) 与 [02-基础数据集](./02-基础数据集.md) 的计数结构判定中。本文件先立档，**逐条判定待按 [G01–G12 规则库](../../../../05-Gestalt视觉组织原则/01-规则库/) 核验后回填，不得预填**。\n\n'
           + '## 一、待回答的三个问题\n\n'
           + '1. 起主导作用的 Gestalt 原则是哪些？（判据见规则库各条「判定式」节）\n'
           + '2. 是否存在线索冲突或易误读处？（方法见 [03-跨原则对照实验](../../../../05-Gestalt视觉组织原则/03-跨原则对照实验.md) 的四步测试）\n'
           + '3. 对设计的可迁移经验是什么？\n\n'
           + '## 二、本案可用的既有证据\n\n'
           + '- 视觉编码与通道使用：[04-视觉编码分析](./04-视觉编码分析.md)\n'
           + '- 可数结构与分组证据：[02-基础数据集](./02-基础数据集.md)\n\n'
           + '## 三、逐条判定（待执行）\n\n'
           + '| G 编号 | 是否主导 | 证据 | 冲突 |\n|---|---|---|---|\n'
           + '| G01–G12 | 待核验 | 待核验 | 待核验 |\n')
    write(new_dir + '/07-Gestalt分析.md', d07)

    # 08 信息轮盘测定（V4 框架，人工门禁待执行）
    d08 = ('# %s-CASE-%s｜08 信息轮盘测定\n\n' % (tag, newnum)
           + '> V4 镜像说明：按参考库模板必建，套用 [01-信息轮盘测定表与诊断模板](../../../../07-信息轮盘测定/01-信息轮盘测定表与诊断模板.md)。**人工测定分尚未执行**（须人工逐轴打分，禁止预填），以下先登记判据来源。\n\n'
           + '## 一、轮盘六轴初判登记（供人工测定参考）\n\n'
           + '| 轴 | 判据 | 本案状态 |\n|---|---|---|\n'
           + '| 抽象—具象 | 图面主体风格 | 见 [00-案例概览](./00-案例概览与原图来源.md) |\n'
           + '| 功能—装饰 | 编码 vs 装饰比例 | 见 [04-视觉编码分析](./04-视觉编码分析.md) |\n'
           + '| 密—疏 | 信息密度 | 见 [02-基础数据集](./02-基础数据集.md) |\n'
           + '| 通用—定制 | 视觉语言通用性 | 见 [04-视觉编码分析](./04-视觉编码分析.md) |\n'
           + '| 暗—明 | 色调 | 见 [00-案例概览](./00-案例概览与原图来源.md) |\n'
           + '| 连续—离散 | 阅读路径 | 见 [05-视觉叙事分析](./05-视觉叙事分析.md) |\n\n'
           + '## 二、油墨比与图表垃圾初判\n\n'
           + '定量计算待执行；既有定性线索见 [03-统计图形分析](./03-统计图形分析.md) 与 [04-视觉编码分析](./04-视觉编码分析.md)。\n\n'
           + '## 三、测定结论（待人工门禁执行后填写）\n\n'
           + '- 六轴定位：待测\n- 油墨比：待测\n- 失衡警示：待测\n')
    write(new_dir + '/08-信息轮盘测定.md', d08)

    # 旧文件归档 + CSV / 图片改名
    for fn in ['分析.md', 'README.md', '原图来源.md', '数据字典.md']:
        p = new_dir + '/' + fn
        if os.path.exists(A(p)):
            mv(p, '%s/%s/%s/%s' % (arch_case, newt, newcase, fn), record=False)
    if os.path.exists(A(new_dir + '/原图.webp')):
        mv_from(orig_prefix + '/原图.webp', new_dir + '/原图.webp', new_dir + '/' + artwork + '.webp')
    for c in sorted(glob.glob(A(new_dir + '/*.csv'))):
        b = os.path.basename(c).replace(os.sep, '/')
        nb = b
        if b == '基础数据集.csv':
            nb = '02-基础数据集.csv'
        elif b == '辅助指标.csv':
            nb = '02-辅助指标.csv'
        elif not b.startswith('02-'):
            nb = '02-' + b
        if nb != b:
            mv_from(orig_prefix + '/' + b, new_dir + '/' + b, new_dir + '/' + nb)

    # 旧链接重定向（FILE_MAP：旧完整路径 → 新文件）
    for oldfn, newfn in [('分析.md', '00-案例概览与原图来源.md'), ('README.md', '00-案例概览与原图来源.md'),
                         ('原图来源.md', '00-案例概览与原图来源.md'), ('数据字典.md', '02-基础数据集.md')]:
        FILE_MAP[orig_prefix + '/' + oldfn] = new_dir + '/' + newfn
    FILE_MAP[orig_prefix + '/原图.webp'] = new_dir + '/' + artwork + '.webp'
    FILE_MAP[orig_prefix + '/基础数据集.csv'] = new_dir + '/02-基础数据集.csv'
    FILE_MAP[orig_prefix + '/辅助指标.csv'] = new_dir + '/02-辅助指标.csv'

    n_files = len(glob.glob(A(new_dir + '/*')))
    case_stats.append((newt, newcase, n_files))
    print('  %s / %s -> %s（%d 文件）' % (oldt, oldcase, newcase, n_files))

# ---------------- 8. 02 / 03 层根文件改名 ----------------
print('== 8. 根文件改名 ==')
mv_from('02-信息图形类型案例/00-类型总览.md', '02-信息图形类型案例/00-类型总览.md',
        '02-信息图形类型案例/00-类型标签总览.md')
mv_from('03-ISOTYPE信息图/01-图符语言与视觉编码.md', '03-ISOTYPE信息图/01-图符语言与视觉编码.md',
        '03-ISOTYPE信息图/02-图符语言与视觉编码.md')

# ---------------- 保存映射 ----------------
json.dump({'FILE_MAP': FILE_MAP, 'DIR_MOVES': DIR_MOVES},
          open(HERE + '/_v4_moves.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print()
print('FILE_MAP 条目: %d | DIR_MOVES 条目: %d' % (len(FILE_MAP), len(DIR_MOVES)))
print('案例拆分完成: %d 案' % len(case_stats))
print('映射已保存 .workbuddy/_v4_moves.json')
