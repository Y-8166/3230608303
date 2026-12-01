"""只读自检：全库 Markdown 相对链接 + 锚点有效性。不修改任何文件。"""
import os, re, glob, urllib.parse, collections

ROOT = '.'
SKIP = ('.git', '.workbuddy')
LINK = re.compile(r'!?\[[^\]\n]*\]\(([^)\n]+)\)')
HEAD = re.compile(r'^#{1,6}\s+(.+?)\s*$', re.M)


PUNCT = set('`*_~[]()（）「」『』“”‘’·，,。.：:；;！!？?/\\|<>《》—–\'"#$%&+=@^')


def slug(title):
    t = title.strip().lower()
    t = ''.join(c for c in t if c not in PUNCT)
    t = re.sub(r'\s+', '-', t)
    return t.strip('-')


def anchors_of(path):
    try:
        txt = open(path, encoding='utf-8').read()
    except Exception:
        return set()
    out = set()
    for m in HEAD.finditer(txt):
        out.add(slug(m.group(1)))
    return out


md_files = []
for p in glob.glob('**/*.md', recursive=True):
    parts = p.replace('\\', '/').split('/')
    if any(s in parts for s in SKIP):
        continue
    md_files.append(p.replace('\\', '/'))

broken = []
n_links = 0
for md in sorted(md_files):
    txt = open(md, encoding='utf-8').read()
    base = os.path.dirname(md)
    for m in LINK.finditer(txt):
        target = m.group(1).strip()
        if target.startswith(('http://', 'https://', 'mailto:', '#')):
            if target.startswith('#'):
                n_links += 1
                if slug(target[1:]) not in anchors_of(md):
                    broken.append((md, target, '同文件锚点不存在'))
            continue
        n_links += 1
        if '#' in target:
            pathpart, anchor = target.split('#', 1)
        else:
            pathpart, anchor = target, ''
        if not pathpart:
            continue
        pathpart = urllib.parse.unquote(pathpart)
        full = os.path.normpath(os.path.join(base, pathpart)).replace('\\', '/')
        if not os.path.exists(full):
            broken.append((md, target, '目标文件不存在: ' + full))
            continue
        if anchor and full.endswith('.md'):
            if slug(urllib.parse.unquote(anchor)) not in anchors_of(full):
                broken.append((md, target, '目标锚点不存在'))

print('Markdown 文件: %d' % len(md_files))
print('相对链接总数: %d' % n_links)
print('断链/坏锚点: %d' % len(broken))
if broken:
    c = collections.Counter(md for md, _, _ in broken)
    print('\n按文件分布:')
    for md, n in c.most_common(20):
        print('  %3d  %s' % (n, md))
    print('\n明细（前 40 条）:')
    for md, t, why in broken[:40]:
        print('  %s\n     -> %s\n     %s' % (md, t, why))
else:
    print('\n全绿：0 断链、0 坏锚点')
