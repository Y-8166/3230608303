"""皖里寻早 V9 只读核对。Python 3.9+，无第三方依赖。"""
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
ASSETS = ROOT / '05-设计规范与数字资产' / 'V9'
STEM = '皖里寻早_安徽十六市早餐图鉴V9'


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
lookup = {t.get('data-food'): t for t in food}
assert len(food) == 116 and set(lookup) == set(current)
positions = entries(HERE / 'V9-目录行位.csv', 3)
assert [t.get('data-food') for t in food] == list(positions)
assert sorted(r[3] for r in positions.values() if r[10]=='主盘示例') == ['AH016','AH040','AH070','AH087']
assert len([r for r in positions.values() if r[10]=='金色示例']) == 2
assert [x.get('data-food') for x in food if x.find('./path[@fill="#ffe6a4"]') is not None] == ['AH021', 'AH025']
city, groups, methods, matrix = Counter(), defaultdict(list), defaultdict(list), defaultdict(list)
freq, changes = Counter(), set()
for j, (fid, r) in enumerate(current.items(), 1):
    o = old[fid]
    node = lookup[fid]
    pos = positions[fid]
    assert pos[1] == r[4] and pos[4:8] == [r[2], r[3], r[8], r[0]]
    assert node.get('data-index') == r[0]
    tx, ty = node.find('./g[@transform]').get('transform')[10:-1].split()
    assert tx == ['66','648','1229','1810'][int(pos[8])-1] and float(ty) == float(pos[9])
    assert node.findtext('title') == ' · '.join([fid,r[2],r[3],r[4],r[8]])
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
assert len(keys) == 17 and set(groups) == {k.get('data-kind') for k in keys} == set(stats)
assert {r[1] for r in current.values() if r[5] == '暂列'} == {'AH003', 'AH096'}
ticks = board.findall('.//path[@data-tick]')
ordered = sorted(positions.values(), key=lambda t: (int(t[0]),int(t[2])))
assert len(ticks) == len(ordered) == 116
counts = Counter(r[4] for r in current.values())
lead = counts.most_common(4)
assert lead == [('饼粑',20),('汤羹',19),('条面',13),('包馒',12)]
major = sum(n for k,n in lead)
assert major == 64 and round(100*major/len(current),1) == 55.2
assert '55.2%' in [e.text for e in board.findall('.//text')]
for j, (t,row) in enumerate(zip(ticks,ordered)):
    assert t.get('data-tick') == row[3]
    main = row[1] in dict(lead)
    assert main == (j < major) and t.get('data-major') == str(int(main))
    assert t.get('fill') == ('#bd391e' if main else '#1d766c')
    assert abs(float(t.get('transform')[7:-1]) - (j-31.5)*360/116) < 0.000001
    assert t.get('d') == ticks[0].get('d')
assert [g.get('data-item') for g in board.find('.//g[@id="atlas"]').findall('.//g[@data-symbol]')] == ['AH070','AH040','AH087','AH016']
for node in keys:
    key = node.get('data-kind')
    ids = groups[key]
    assert [m.get('data-food') for m in node.findall('./g[@data-food]')] == ids
    assert int(node.get('data-count')) == len(ids) == int(stats[key][1])
    assert int(node.get('data-cities')) == int(stats[key][2]) == len(set(current[f][3] for f in ids))
    assert [int(positions[f][2]) for f in ids] == list(range(1,len(ids)+1))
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
assert len(parts) == 7
for part in parts[:5]:
    for item in xml(part).findall('g'):
        ref = board.find('.//g[@id="%s"]' % item.get('id'))
        assert ref is not None and ET.tostring(item) == ET.tostring(ref), part
icons = entries(ASSETS / '图符与编号.csv', 0)
assert len(icons) == 17
gallery = xml(parts[5])
extra_list = xml(parts[6])
assert ET.tostring(extra_list.find('./g[@id="catalog"]')) == ET.tostring(board.find('./g[@id="catalog"]'))
summary = extra_list.findall('.//g[@data-summary]')
assert len(summary) == 17 and {t.get('data-summary') for t in summary} == set(groups)
for t in summary:
    key = t.get('data-summary')
    right = sum(current[x][7] != '0' for x in groups[key])
    assert len(t.findall('rect')) == len(groups[key])
    assert len(t.findall('./rect[@fill="#123c3c"]')) == right
    assert t.findall('text')[-1].text == f'{right}/{len(groups[key])}'
symbols = {t.get('data-symbol'):t for t in board.findall('.//g[@data-symbol]')}
assert len(symbols) == len(list((ASSETS/'单件').glob('*.svg'))) == 17
assert {k for k,sym in symbols.items() if not sym.get('data-item')} == {'G04','G10'}
for no, row in icons.items():
    kind = row[1]
    assert ET.tostring(xml(ASSETS/row[4]).find('g')) == ET.tostring(symbols[no])
    assert ET.tostring(gallery.find(f'.//g[@data-symbol="{no}"]')) == ET.tostring(symbols[no])
    assert row[6] == symbols[no].get('data-item')
    if row[6]:
        assert row[6] in groups[kind] and row[7] == current[row[6]][2]
    assert all(positions[z][0] == row[11] for z in groups[kind])
    assert row[2:4] == stats[kind][1:3] and set(row[5].split('|')) == set(groups[kind])
    assert gallery.find('./g[@id="%s"]' % no).get('data-kind') == kind
    assert f'{no}　{row[2]} 条 · {row[3]} 市' in ''.join(gallery.itertext())
files = {'pdf': '29e37a8f6d8ed90f38e196ad2045122fda246f9abf415416786ac822aa41d7ba',
         'png': '4a0fabb2924146c59fc5cd62173a12a02930b799d8e936555eda9e29a0ba98f8'}
for ext, digest in files.items():
    data = (HERE / (STEM+'.'+ext)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, ext
    if ext == 'png':
        assert struct.unpack('>II', data[16:24]) == (2401, 3360)
print('V9 / 数据 V10 | 116 个原编号，114 条归入 16 组（含暂列 2 条），2 条待核。')
print('数据 V10 沿用。与数据 V9 相比，新增 6 条做法，AH077 另有佐证，计数不变。')
print('盘沿 116 格，20 + 19 + 13 + 12 = 64，占 55.2%。其余 52 条包含 2 条形态待核。')
print('17 个组标、样张及原图逐一相符。15 个食物示意，G04 字印和 G10 问号。')
print('16 市合计、272 格成品矩阵、112 格做法矩阵及附图、16 条覆盖条形、横排名录、行位和字标、7 组计数横线、七份拆件和各组做法覆盖核对通过。')
print('加热记录 88 条，未详 28 条。82 + 6 × 2 = 94 个标记。')
print('　'.join(f'{k} {len(methods[k])}' for k in ops))
print('PDF 与 PNG 文件校验通过。以上均为技术核对，未作人工评分或签核。')
