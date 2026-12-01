# -*- coding: utf-8 -*-
"""汇总 16 案证据，供逐案打分参考（临时脚本，不入库）"""
import glob, os, re, io, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASE_GLOB = os.path.join(ROOT, '02-信息图形类型案例', '*', '案例', 'CASE-*')
KEYS = ['抽象', '具象', '写实', '模拟', '装饰', '修饰', '插画', '图标', '摄影', '照片',
        '密度', '致密', '留白', '疏朗', '拥挤', '多', '面板', '通用', '定制', '创新',
        '暗', '深底', '亮底', '色调', '配色', '阅读路径', '连续', '离散', '并列',
        '油墨', '图表垃圾', '3D', '立体', '轴测', '层级', '刻度', '图例', '文字',
        '几何', '符号', '数字', '曲线', '面积', '尺寸', '颜色', '色块']

out = io.StringIO()
cases = sorted(glob.glob(CASE_GLOB))
for d in cases:
    tag = d.replace('\\', '/').split('/案例/')[-1]
    typ = d.replace('\\', '/').split('/')[2] if False else ''
    p = d.replace('\\', '/').split('/')
    typ = p[-3] if len(p) >= 3 else ''
    out.write('\n' + '=' * 100 + '\n')
    out.write('### %s | %s\n' % (typ, tag))
    for fn in ['00-案例概览与原图来源.md', '03-统计图形分析.md',
               '04-视觉编码分析.md', '05-视觉叙事分析.md']:
        fp = os.path.join(d, fn)
        if not os.path.isfile(fp):
            continue
        t = open(fp, encoding='utf-8').read()
        out.write('\n-- %s (%d 字符) --\n' % (fn, len(t)))
        if fn.startswith('00'):
            # 概览：去掉引用块后取正文前 450 字
            body = '\n'.join(l for l in t.splitlines() if not l.strip().startswith('>'))[:450]
            out.write(body + '\n')
        else:
            lines = [l.strip() for l in t.splitlines()
                     if l.strip() and any(k in l for k in KEYS)
                     and not l.strip().startswith('>') and not l.strip().startswith('#')]
            # 去重、限量
            seen = set(); picked = []
            for l in lines:
                k = l[:40]
                if k in seen: continue
                seen.add(k); picked.append(l)
            for l in picked[:14]:
                out.write('  ' + l[:150] + '\n')

txt = out.getvalue()
open(os.path.join(ROOT, '.workbuddy', '_score_digest.txt'), 'w', encoding='utf-8').write(txt)
print('案例数:', len(cases), '| 摘要字符:', len(txt))
