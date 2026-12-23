"""皖里寻早 V7 只读核对。Python 3.9+，无第三方依赖。"""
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
D = DATA / 'V9'
ASSETS = ROOT / '05-设计规范与数字资产' / 'V7'
STEM = '皖里寻早_安徽十六市早餐图鉴V7'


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


old = entries(DATA / 'V6展板逐格追溯.csv', 1)
current = entries(D / '逐格追溯.csv', 1)
assert current.keys() == old.keys() and len(current) == 116
sources = entries(ROOT / '02-原始资料' / 'V9-加热与形态补证.csv', 2)
assert len(sources) == 14
shape = defaultdict(list)
heat = {}
for key, row in sources.items():
    fid = row[0]
    assert row[1] == current[fid][2] and row[9].startswith('https://')
    if row[7]:
        assert fid not in heat and old[fid][8] == '未详'
        heat[fid] = row[7]
        assert current[fid][9] == ' | '.join(f'{m} / {fid}-{key}-V9' for m in row[7].split('、'))
    else:
        shape[fid].append(key)
assert len(heat) == 11 and set(shape) == {'AH056', 'AH075'}
assert [x[0] for x in sources.values() if x[10] == '检索节选'] == ['AH077']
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
    expected = {'AH056': '豆丝与豆块', 'AH075': '饼粑'}.get(fid, o[4].replace('丝片小食', '豆丝与豆块'))
    assert r[4] == expected and set(filter(None, r[10].split('、'))) == set(shape.get(fid, [])), fid
    assert r[5] == ('工作归组' if fid in shape else o[5])
    assert r[8] == heat.get(fid, o[8]), fid
    if fid not in heat:
        assert r[9] == o[9]
    if r[4] != o[4] or fid in heat:
        changes.add(fid)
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
assert freq == {0: 34, 1: 76, 2: 6} and len(methods) == 7
assert len(city) == 16 and len(groups) == 17 and groups['形态待核'] == ['AH086', 'AH112']
assert set(entries(D / '变更对照.csv', 0)) == changes and len(changes) == 17
assert set(entries(D / '待核记录.csv', 0)) == {r[1] for r in current.values() if r[7] == '0'} | {'AH077'}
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
nums = [int(n.text) for n in totals.findall('./text') if n.text and n.text.isdigit() and float(n.get('x')) > 1207]
widths = [float(t.get('width')) for t in totals.findall('./rect[@x="1207"]')]
assert widths == [count * 7.5 for count in nums]
assert len(cities) == len(nums) == 16 and dict(zip(cities, nums)) == city
bars = board.findall('.//g[@data-method]')
ops = entries(D / '加热统计.csv', 0)
assert len(bars) == 7 and set(ops) == set(methods)
for bar in bars:
    op = bar.get('data-method')
    assert ops[op][2].split('、') == methods[op]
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
files = {'pdf': '5ca6e2e4076adb421ac33831f5845d4f8c40a80c40d4a55f0b2be9d8fc7d7ee5',
         'png': 'a1aa6c8af5a4baf2703dbf9f36c5bd52ac9335ebf0bd6faaab3a095ae5788d80'}
for ext, digest in files.items():
    data = (HERE / (STEM+'.'+ext)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, ext
    if ext == 'png':
        assert struct.unpack('>II', data[16:24]) == (2401, 3360)
print('V7 / 数据 V9 | 116 个原编号，114 条归入 16 组（含暂列 2 条），2 条待核。')
print('14 条补证记录，11 条新增加热信息，2 条补形态。17 行变更含 4 条仅更名。')
print('16 市合计、272 格矩阵、早餐环顺序、各格字标、7 组计数横线及六份拆件核对通过。')
print('加热记录 82 条，未详 34 条。76 + 6 × 2 = 88 个标记。')
print('　'.join(f'{k} {len(methods[k])}' for k in ops))
print('PDF 与 PNG 文件校验通过。以上均为技术核对，未作人工评分或签核。')
