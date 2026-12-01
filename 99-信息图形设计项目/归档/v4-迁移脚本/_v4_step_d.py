# -*- coding: utf-8 -*-
"""V4 迁移 · 第四步（D）：G11 严格对齐 + 全库最终自检。"""
import os, re, json, glob, posixpath, csv, collections
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
os.chdir(ROOT)


def A(p):
    return p.replace('/', os.sep)


def read(p):
    return open(A(p), encoding='utf-8').read()


def write(p, s):
    with open(A(p), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


# ---- G11 文件名严格对齐参考库 ----
old11 = '05-Gestalt视觉组织原则/01-规则库/G11-图底关系-Figure-Ground.md'
new11 = '05-Gestalt视觉组织原则/01-规则库/G11-图底关系-Figure–Ground-Organization.md'
if os.path.isfile(A(old11)):
    os.rename(A(old11), A(new11))
    print('G11 已改名为参考库同名文件')
    n = 0
    for md in glob.glob(A('**/*.md'), recursive=True):
        p = md.replace(os.sep, '/')
        if p.startswith(('.workbuddy', '.git')):
            continue
        t = read(p)
        if 'G11-图底关系-Figure-Ground.md' in t:
            t = t.replace('G11-图底关系-Figure-Ground.md', 'G11-图底关系-Figure–Ground-Organization.md')
            write(p, t)
            n += 1
    print('  同步修正 %d 份文档中的引用' % n)
    mv = json.load(open(HERE + '/_v4_moves.json', encoding='utf-8'))
    for k, v in mv['FILE_MAP'].items():
        if v == old11:
            mv['FILE_MAP'][k] = new11
    json.dump(mv, open(HERE + '/_v4_moves.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- 链接存在性 + 锚点自检 ----
LINK_RE = re.compile(r'(!\[[^\]\n]*\]|\[[^\]\n]*\])\(([^)\n]+)\)')


def slug(title):
    t = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', title.strip().lower())
    return t.strip().replace(' ', '-')


def titles_of(p):
    out = set()
    for line in read(p).splitlines():
        m = re.match(r'^#{1,6}\s+(.+?)\s*$', line)
        if m:
            out.add(slug(m.group(1)))
    return out


broken, badanchor, total = [], [], 0
for md in glob.glob(A('**/*.md'), recursive=True):
    p = md.replace(os.sep, '/')
    if p.startswith(('.workbuddy', '.git')):
        continue
    base = posixpath.dirname(p)
    for m in LINK_RE.finditer(read(p)):
        target = m.group(2)
        if target.startswith(('http://', 'https://', 'mailto:', '#')) or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
            continue
        total += 1
        pathpart = target.split('#')[0]
        anchor = target.split('#', 1)[1] if '#' in target else ''
        if not pathpart:
            continue
        rp = posixpath.normpath(posixpath.join(base, pathpart))
        rp = unquote(rp)
        if not (os.path.isfile(A(rp)) or os.path.isdir(A(rp))):
            broken.append((p, target))
            continue
        if anchor and os.path.isfile(A(rp)) and rp.endswith('.md'):
            if slug(anchor) not in titles_of(rp):
                badanchor.append((p, target))
print()
print('=== 链接自检 ===')
print('  链接总数 %d | 断链 %d | 锚点待核 %d' % (total, len(broken), len(badanchor)))
for p, t in broken[:10]:
    print('    断链 %s -> %s' % (p, t))
for p, t in badanchor[:12]:
    print('    锚点 %s -> %s' % (p, t))

# ---- 数据守恒 ----
base_line = json.load(open(HERE + '/_baseline.json', encoding='utf-8'))
mds = [p.replace(os.sep, '/') for p in glob.glob(A('**/*.md'), recursive=True)
       if not p.replace(os.sep, '/').startswith(('.workbuddy', '.git'))]
chars = sum(len(read(p)) for p in mds)
csvs = [p.replace(os.sep, '/') for p in glob.glob(A('**/*.csv'), recursive=True)
        if not p.replace(os.sep, '/').startswith(('.workbuddy', '.git'))]
rows = 0
for c in csvs:
    with open(A(c), encoding='utf-8-sig', newline='') as f:
        rows += sum(1 for _ in csv.reader(f)) - 1
webps = glob.glob(A('**/*.webp'), recursive=True)
cases = sorted(glob.glob(A('02-信息图形类型案例/*/案例/CASE-*')))
need = ['00-案例概览与原图来源.md', '01-基础逻辑分析.md', '02-基础数据集.md',
        '03-统计图形分析.md', '04-视觉编码分析.md', '05-视觉叙事分析.md',
        '07-Gestalt分析.md', '08-信息轮盘测定.md']
miss = []
for c in cases:
    for f in need:
        if not os.path.isfile(A(c + '/' + f)):
            miss.append(c.replace(os.sep, '/') + '/' + f)
g12 = sorted(glob.glob(A('05-Gestalt视觉组织原则/01-规则库/G*.md')))
arch_old = glob.glob(A('99-信息图形设计项目/归档/02-案例旧体例（V4前）/*/*/*.md'))
print()
print('=== 数据守恒 ===')
print('  Markdown %d 份 / %d 字符（基线 %d 份 / %d 字符，只增不减：%s）'
      % (len(mds), chars, base_line['md_count'], base_line['md_chars'], 'OK' if chars >= base_line['md_chars'] else 'FAIL'))
print('  CSV %d 张 / %d 行（基线 9 张 / %d 行）| webp %d（基线 16）'
      % (len(csvs), rows, base_line['csv_rows'], len(webps)))
print('  案例目录 %d（基线 16）| 每案 8 必备文档缺失 %d' % (len(cases), len(miss)))
print('  G01–G12 规则文档 %d 份（应为 12）| 归档区旧案例文档 %d 份（应为 64）'
      % (len(g12), len(arch_old)))
for p in miss[:10]:
    print('    缺: ' + p)

# ---- 结构对齐 ----
print()
print('=== 顶层结构 ===')
top = sorted(x for x in os.listdir('.') if not x.startswith('.') and os.path.isdir(x))
print('  编号板块:', ', '.join(top))
d = json.load(open(HERE + '/_ref_tree.json', encoding='utf-8'))
t = [x['path'] for x in d['tree'] if x['type'] == 'blob']
missing = [p for p in t if p != 'README.md' and not ('/案例/CASE-0001-' in p)
           and not os.path.exists(A(p))]
print('  参考库 V4 规范文件清单缺失 %d 项（应 0）' % len(missing))
for p in missing:
    print('    ' + p)

json.dump({'broken': broken, 'badanchor': badanchor, 'md': len(mds), 'chars': chars,
           'csv': len(csvs), 'rows': rows, 'webp': len(webps), 'cases': len(cases),
           'missing_files': missing, 'case_missing': miss},
          open(HERE + '/_v4_final.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
