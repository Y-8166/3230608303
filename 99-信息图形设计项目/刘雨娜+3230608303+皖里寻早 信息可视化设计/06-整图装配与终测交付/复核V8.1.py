"""皖里寻早 V8.1 只读核对。Python 3.9+，无第三方依赖。"""
import csv
import hashlib
import struct
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

if not __debug__:
    raise SystemExit("核对时请关闭 Python 的 -O 选项")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / '03-数据集与统计派生'
D = DATA / 'V10'
ASSETS = ROOT / '05-设计规范与数字资产' / 'V8.1'
STEM = '皖里寻早_安徽十六市早餐图鉴V8.1'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    assert all(len(row) == len(rows[0]) for row in rows), path
    return rows[1:]


def entries(path, key):
    rows = read(path)
    keyed = {r[key]: r for r in rows}
    assert len(keyed) == len(rows), path
    return keyed


def xml(path):
    tree = ET.parse(path).getroot()
    for item in tree.iter():
        item.tag = item.tag.split('}')[-1]
    assert tree.find('.//image') is None
    return tree


old = entries(DATA / 'V9' / '逐格追溯.csv', 1)
current = entries(D / '逐格追溯.csv', 1)
assert list(current) == list(old) and len(old) == 116
sources = entries(ROOT / '02-原始资料' / 'V10-来源与使用范围.csv', 0)
evidence = read(ROOT / '02-原始资料' / 'V10-补证与排除记录.csv')
assert len(sources) == 114 and len(evidence) == 19
assert len(set(r[2] for r in sources.values())) == 110
heat, adopted = {}, {}
for row in evidence:
    fid, label, key = row[:3]
    assert key in sources and row[10] == sources[key][2] and row[10].startswith('https://')
    assert current[fid][2] == label
    if row[7]:
        assert fid not in adopted
        adopted[fid] = key
        assert current[fid][9] == f'{row[7]} / {fid}-{key}-V10'
        if old[fid][8] == '未详':
            heat[fid] = row[7]
        else:
            assert fid == 'AH077' and row[7] == old[fid][8] == '烤'
assert len(heat) == 6 and len(adopted) == 7
board = xml(HERE / (STEM + '.svg'))
food = board.findall('.//g[@data-food]')
assert [t.get('data-food') for t in food] == list(current)
assert [x.get('data-food') for x in food if x.find('./path[@fill="#ffe6a4"]') is not None] == ['AH021', 'AH025']
city, groups, methods, matrix = Counter(), defaultdict(list), defaultdict(list), defaultdict(list)
freq, changes = Counter(), set()
for j, (fid, r) in enumerate(current.items(), 1):
    o = old[fid]
    node = food[j-1]
    assert r[2:4] == o[2:4] and r[6] == o[6] and int(r[0]) == j, fid
    assert r[:7] == o[:7] and r[10] == o[10], fid
    assert r[8] == heat.get(fid, o[8]), fid
    if fid not in adopted:
        assert r[9] == o[9], fid
    if r[8:10] != o[8:10]:
        changes.add(fid)
    assert node.findtext('title').endswith(' · ' + r[8])
    ops = [] if r[8] == '未详' else r[8].split('、')
    assert len(set(ops)) == len(ops) == int(r[7])
    assert sorted(k.get('data-heat') for k in node.findall('./g[@data-heat]')) == sorted(ops), fid
    labels = [t.text for t in node.findall('./g[@transform]/text')]
    assert labels == [r[3], r[2].split('（')[0]] + (['*'] if r[5] == '暂列' else []), fid
    for k in node.findall('./g[@data-heat]'):
        assert k.findtext('text') == k.get('data-heat')[0]
    freq[len(ops)] += 1
    for op in ops:
        methods[op].append(fid)
    groups[r[4]].append(fid)
    city[r[3]] += 1
    matrix[r[3], r[4]].append(fid)
assert freq == {0: 28, 1: 82, 2: 6} and len(methods) == 7
assert len(city) == 16 and len(groups) == 17 and groups['形态待核'] == ['AH086', 'AH112']
assert set(entries(D / '变更对照.csv', 0)) == changes == set(adopted)
assert set(entries(D / '待核记录.csv', 0)) == {r[1] for r in current.values() if r[7] == '0'}
geo = board.findall('.//g[@data-geo]')
assert len(geo) == 16 and {g.get('data-geo'): int(g.get('data-total')) for g in geo} == city
stats = entries(D / '成品统计.csv', 0)
keys = board.findall('.//g[@data-kind]')
assert list(groups) == [k.get('data-kind') for k in keys] == list(stats)
for node in keys:
    key = node.get('data-kind')
    ids = groups[key]
    assert [m.get('data-food') for m in node.findall('./g[@data-food]')] == ids
    assert int(node.get('data-count')) == len(ids) == int(stats[key][1])
    assert int(stats[key][2]) == len(set(current[f][3] for f in ids))
    assert stats[key][4].split('、') == ids
dots = board.findall('.//g[@data-combination]')
cells = read(D / '地市成品.csv')
assert len(dots) == len(cells) == len(set(n.get('data-combination') for n in dots)) == 272
assert {(t[0], t[1]) for t in cells} == {(c, g) for c in city for g in groups}
look = {n.get('data-combination'): n for n in dots}
for c, g, count, ids in cells:
    node = look[c+'-'+g]
    assert int(count) == len(matrix[c, g]) == int(node.get('data-n'))
    assert ids == '、'.join(matrix[c, g])
    if int(count):
        assert node.findtext('text') == count
    else:
        assert node.find('ellipse') is not None and node.find('text') is None
totals = board.find('.//g[@id="city-comparison"]')
cities = [n.text for n in totals.findall('./text[@x="78"]') if n.text in city]
covered = totals.findall('./g[@data-coverage]')
counts = entries(D / '地市加热覆盖.csv', 0)
details = read(D / '地市做法明细.csv')
assert len(cities) == len(counts) == len(covered) == 16 and cities == list(counts)
assert len(details) == 112 and set((r[0], r[1]) for r in details) == {(c, k) for c in city for k in methods}
extra = xml(ASSETS.parent / "V8-地市做法对照.svg")
aux = extra.findall('.//g[@data-cell]')
assert len(aux) == 112
aux = {t.get('data-cell'): t for t in aux}
for c, method, n, ids in details:
    panel = aux[c+'-'+method]
    assert int(panel.get('data-count')) == len(panel.findall('rect')) == int(n)
    assert panel.findtext('text') == (n if int(n) else None)
    expected = [i for i in methods[method] if current[i][3] == c]
    assert int(n) == len(expected) and '、'.join(expected) == ids
for node, c in zip(covered, cities):
    items = [r for r in current.values() if r[3] == c]
    blank = [r[1] for r in items if r[7] == '0']
    both = sum(r[7] == '2' for r in items)
    total, known = len(items), len(items)-len(blank)
    assert node.get('data-coverage') == c
    assert int(node.get('data-known')) == known and int(node.get('data-n')) == city[c] == total
    assert node.findtext('text') == f'{known}/{total}'
    assert [round(float(t.get('width')),1) for t in node.findall('rect')] == [round(n*5.8,1) for n in dict.fromkeys([total,known]) if n]
    assert list(map(int, counts[c][1:6])) == [total, known, len(blank), both, known+both]
    assert counts[c][-1] == '、'.join(blank)
    assert [int(t) for t in counts[c][6:13]] == [int(r[2]) for r in details if r[0] == c]
bars = board.findall('.//g[@data-method]')
ops = entries(D / '加热统计.csv', 0)
assert len(bars) == 7 and set(ops) == set(methods)
for bar in bars:
    op = bar.get('data-method')
    assert ops[op][2].split('、') == methods[op] == [n.get('data-id') for n in bar.findall('./rect')]
    reach = set(current[i][3] for i in methods[op])
    assert int(ops[op][3]) == len(reach) == int(bar.get('data-reach'))
    assert set(ops[op][4].split('、')) == reach and bar.findall('./text')[-1].text == f'{len(reach)} 市'
    assert int(ops[op][5]) == len(set(current[i][4] for i in methods[op]))
    assert len(methods[op]) == int(ops[op][1]) == int(bar.get('data-count')) == len(bar.findall('rect')) == int(bar.findtext('text'))
parts = sorted(ASSETS.glob('*.svg'))
assert len(parts) == 6
for part in parts[:5]:
    for item in xml(part).findall('g'):
        ref = board.find('.//g[@id="%s"]' % item.get('id'))
        assert ref is not None and ET.tostring(item) == ET.tostring(ref), part
icons = entries(ASSETS / '图符与编号.csv', 0)
assert len(icons) == 17
gallery = xml(parts[-1])
for no, row in icons.items():
    kind = row[1]
    assert row[2:4] == stats[kind][1:3] and set(row[5].split('|')) == set(groups[kind])
    assert gallery.find('./g[@id="%s"]' % no).get('data-kind') == kind
    assert f'{no}　{row[2]} 条 · {row[3]} 市' in ''.join(gallery.itertext())
import json
lookup=(HERE/'V8.1-扇格查证册.html').read_text(encoding='utf8')
records=json.loads(lookup.split('const data=',1)[1].split(';\nfunction matches',1)[0])
assert [t['r'] for t in records]==list(current.values())
for t in records:
    assert t['src'] and all(s==sources[s[0]][:3] for s in t['src'])
symbols={z.get('data-symbol'):z for z in board.findall('.//g[@data-symbol]')}
assert len(symbols)==17
for no,r in icons.items():
    mark=symbols[no]
    assert mark.get('data-item')==r[6]
    assert not r[6] or r[6] in groups[r[1]]
    assert ET.tostring(mark)==ET.tostring(xml(ASSETS/r[4]).find('g'))
    assert ET.tostring(mark)==ET.tostring(gallery.find(f'.//g[@data-symbol="{no}"]'))
print('查证册 116 行与 V10 一致。17 个单件与样张及展板路径一致。')
files = {'pdf': '893433c74ad7bda8170162589c55ac6bf075e3855f8a85ccfd18a3597e3b4ae0',
         'png': '36a09082fa4fff5a69bdf2c52f76f8c8d389e00968563676499cc4f095599d3d'}
for ext, digest in files.items():
    data = (HERE / (STEM+'.'+ext)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, ext
    if ext == 'png':
        assert struct.unpack('>II', data[16:24]) == (2401, 3360)
print('V8.1 / 数据 V10 | 116 个原编号，114 条归入 16 组（含暂列 2 条），2 条待核。')
print('19 项复访与取舍。新增 6 条加热记录，AH077 另文核对，计数不变。')
print('16 市合计、272 格成品矩阵、112 格做法矩阵及附图、16 条覆盖条形、早餐环顺序、各格字标、7 组计数横线及六份拆件核对通过。')
print('加热记录 88 条，未详 28 条。82 + 6 × 2 = 94 个标记。')
print('　'.join(f'{k} {len(methods[k])}' for k in ops))
print('PDF 与 PNG 文件校验通过。以上均为技术核对，未作人工评分或签核。')
