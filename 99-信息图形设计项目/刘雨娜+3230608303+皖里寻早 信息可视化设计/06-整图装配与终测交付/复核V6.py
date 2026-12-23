"""皖里寻早 V6 的只读复核。Python 3.9 以上，无需安装依赖。
在项目内运行 python 复核V6.py。任意断言失败均应回查源表，勿直接改数。
"""
from pathlib import Path
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET
import csv
import hashlib
import itertools
import struct
import sys

if not __debug__:
    sys.exit("请关闭 -O 优化，以便执行所有核对。")
here = Path(__file__).resolve().parent
root = here.parent
data = root / "03-数据集与统计派生"
p1, v8 = data / "P1", data / "V8"
name = "皖里寻早_安徽十六市早餐图鉴V6"
svg = here / (name + ".svg")

def rows(path, file):
    with (path / (file + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def index(lst, key):
    out = {r[key]:r for r in lst}
    assert len(out) == len(lst) and "" not in out, key
    return out

def lookup(table, name):
    return index(rows(table, name), "编号")

foods = lookup(p1, "逐条核对")
origin = lookup(v8, "成品映射")
pool = lookup(data / "V6", "记录总表")
outside = lookup(data / "V6", "主图外记录")
assert len(pool) == 124 and len(foods) == 116 and len(outside) == 8
assert foods.keys() == origin.keys() == pool.keys() - outside.keys()
assert all(foods[i][k] == origin[i][k] for i in foods for k in ("名称","地市","成品组"))
groups = Counter(x["成品组"] for x in foods.values())
cities = Counter(x["地市"] for x in foods.values())
assert len(groups)==17 and groups["形态待核"]==4 and len(cities)==16
print("样本", len(pool), "主图外",len(outside),"已分组",sum(groups.values())-4,"待核",groups["形态待核"])
sources = lookup(v8, "来源库")
refs = lookup(p1, "来源索引")
assert len(sources)==97 and {i:x["链接"] for i,x in sources.items()} == {i:x["链接"] for i,x in refs.items()}
assert all(k in sources for r in origin.values() for k in r["依据"].split("、"))
methods = ["煮烫","蒸","炸","熬炖焖","炒","煎","烤"]
colors = dict(zip(methods,["#0d7779","#b43c24","#b85a06","#735139","#367343","#6a5680","#963857"]))
heat, carriers, pairs, combos = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
by_version = defaultdict(set)
for r in rows(p1, "载体对照"):
    if r["采用"] == "是" and r["P1分组"] != "未详":
        carriers[r["编号"]].add(r["P1分组"])
        by_version[(r["编号"],r["版本键"])].add(r["P1分组"])
for r in rows(v8,"工艺长表"):
    i,a = r["编号"],r["类别"]
    assert i in foods and r["来源"] in sources
    if r["范围"] in ("辅助线索","仅参照") or a not in methods:
        continue
    heat[i].add(a)
    for c in by_version[(i,r["版本键"])]:
        pairs[i].add((c,a))
        combos[(c,a)].add(i)
for i,r in foods.items():
    assert all(int(r[f])==int(bool(table[i])) for f,table in [("明确热操作",heat),("明确载体",carriers),("同版配对",pairs)]),i
assert {(r["编号"],r["载体组"],r["热操作"]) for r in rows(p1,"同版证据")} == {(i,m,a) for i in foods for m,a in pairs[i]}
mix=Counter(len(heat[i]) for i in foods)
assert mix=={0:45,1:66,2:5}
tot=Counter(a for i in foods for a in heat[i])
print("加热方式数分布",dict(sorted(mix.items())),"标记",sum(tot.values()),"同版配对",sum(bool(pairs[i]) for i in foods))

def matches(r,ids):
    assert int(r["条数"])==len(ids) and set(filter(None,r["编号"].split("|")))==ids,r

cat1=index(rows(p1,"T01成品"),"成品组")
assert cat1.keys() == groups.keys()-{"形态待核"}
for g,r in cat1.items():
    pick={i for i,x in foods.items() if x["成品组"]==g}
    matches(r,pick)
    assert int(r["地市数"])==len({foods[i]["地市"] for i in pick})
t3=index(rows(p1,"T03地区覆盖"),"地市")
assert t3.keys()==cities.keys()
for loc,r in t3.items():
    n=sum(bool(pairs[i]) for i,x in foods.items() if x["地市"]==loc)
    assert (int(r["同版配对"]),int(r["其余记录"]),int(r["全市样本"]))==(n,cities[loc]-n,cities[loc])
    assert abs(float(r["配对率"])-n/cities[loc])<=0.000051
for table,a,b in [("T02地区成品","地市","成品组"),("T04成品工艺","成品组","热操作"),
                  ("T05成品载体","成品组","载体组"),("T06地区工艺","地市","热操作"),
                  ("T07地区载体","地市","载体组"),("T08载体工艺","载体组","热操作")]:
    grid=defaultdict(set)
    for i,r in foods.items():
        if a=="载体组":
            grid=combos
            break
        for val in {"成品组":[r["成品组"]],"热操作":heat[i],"载体组":carriers[i]}[b]:
            grid[(r[a],val)].add(i)
    tb=rows(p1,table)
    axes={"成品组":set(groups),"地市":set(cities),"热操作":set(methods),"载体组":set().union(*carriers.values())}
    keys=set(itertools.product(axes[a],axes[b]))
    assert len(tb)==len(keys) and {(r[a],r[b]) for r in tb}==keys, (table,len(tb),len(keys))
    for r in tb:
        matches(r,grid[(r[a],r[b])])
    if b=="成品组":
        matrix={k:len(v) for k,v in grid.items()}
    print(table,len(tb),"格，非零",sum(bool(v) for v in grid.values()))
for r in rows(p1,"地区热图"):
    assert all(int(r[g])==matrix[r["地市"],g] for g in groups) and int(r["总计"])==cities[r["地市"]]
assert svg.read_bytes()==(root / "04-叙事编码与线框前检" / svg.name).read_bytes()
doc = ET.parse(svg).getroot()
assert doc.get("viewBox")=="0 0 2400 3360"
for e in doc.iter():
    e.tag=e.tag.split("}")[-1]
    assert e.tag not in ("image","script","foreignObject")
def objects(attr):
    key="data-"+attr
    nodes=[e for e in doc.iter("g") if key in e.attrib]
    d={e.get(key):e for e in nodes}
    assert len(d)==len(nodes),key
    return d
def texts(el):
    return [t.text for t in el.iter("text")]
fig=objects("food")
assert fig.keys()==foods.keys()
for i,g in fig.items():
    f=foods[i]
    assert texts(g)[-2:]==[f["地市"],f["名称"].split("（")[0]], i
    assert f["名称"] in g.findtext("title")
    marks=[x for x in g.iter("g") if "data-heat" in x.attrib]
    assert len(marks)==len(heat[i]) and {x.get("data-heat") for x in marks}==heat[i],i
    for x in marks:
        m=x.get("data-heat")
        assert texts(x)==[m[0]] and x.find("ellipse").get("fill")==colors[m]
kinds=objects("kind")
assert kinds.keys()==groups.keys()
for k,g in kinds.items():
    assert int(g.get("data-count"))==groups[k]
    assert {x.get("data-food") for x in g.iter("g") if x.get("data-food")}=={i for i,r in foods.items() if r["成品组"]==k}
geo=objects("geo")
assert geo.keys()==cities.keys()
for city,g in geo.items():
    n=cities[city]
    assert int(g.get("data-total"))==n
    assert g.find("path").get("fill")==next(color for limit,color in [(2,"#e5eddb"),(5,"#b7d7c2"),(9,"#6fac99"),(15,"#297c72"),(20,"#104a47")] if n<=limit)
cells=objects("combination")
assert len(cells)==272
for (loc,category),n in matrix.items():
    g=cells[loc+"-"+category]
    assert int(g.get("data-n"))==n
    assert (texts(g)==[str(n)] if n else (g.find("ellipse") is not None and not texts(g)))
bars=objects("method")
assert set(bars)==set(methods)
for a,g in bars.items():
    lines=g.findall("rect")
    assert int(g.get("data-count"))==len(lines)==tot[a] and texts(g)==[str(tot[a]),a[0],a]
    assert all((r.get("fill"),r.get("width"),r.get("height"))==(colors[a],"68","8") for r in lines)
print("图表核对",len(fig),"条",len(cells),"格",len(geo),"市",dict(tot))
for ext in ("svg","pdf","png"):
    f=here/(name+"."+ext)
    b=f.read_bytes()
    if ext=="png":
        assert b[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",b[16:24])==(2401,3360)
    if ext=="pdf":
        assert b.startswith(b"%PDF-") and b.rstrip().endswith(b"%%EOF")
    digest=hashlib.sha256(b).hexdigest()
    assert digest=={"svg":"3980ee0597bb985027870b17496b0d146e1653c807900ade3c33af6689f20e69",
                    "png":"a00db524b3a497e0bea090f3cd9ce111935a51d61f21dee05ec7bae879727032",
                    "pdf":"71be9f674e71880c9adf44f0a150b74d531b87223a8279d6016c2cc218f351c2"}[ext],ext
    print(ext,len(b),digest)
print("自动检查通过。网页授权、纸样和人工前检终测另行记录。")
