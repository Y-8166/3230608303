# -*- coding: utf-8 -*-
"""V4 迁移 · 收尾（E）：修 5 个失效锚点 + 1 个模板示例链接。"""
import os, glob

os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')

old_link = '[README](../README.md#四案例登记规范)'
new_link = '[案例登记规范](../02-信息图形类型案例/案例录入与知识回写规范.md)'
n = 0
for p in sorted(glob.glob('01-信息图形数据逻辑/*.md')):
    t = open(p, encoding='utf-8').read()
    if old_link in t:
        open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(old_link, new_link))
        n += 1
print('修正锚点链接 %d 处' % n)

p = '99-信息图形设计项目/归档/02-层规范（V4前）/案例分析模板.md'
t = open(p, encoding='utf-8').read()
o = '仅实际存在图片时使用 `![原图](<作品名>.webp)` 形式（示例占位，非真实链接）'
nn = '仅实际存在图片时使用 `![原图]` 加圆括号图片文件名（示例占位 `作品名.webp`，非真实链接）'
if o in t:
    open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(o, nn))
    print('模板示例链接已改为非链接写法')
