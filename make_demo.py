"""Generates a small synthetic demo (no third-party imagery): python make_demo.py"""
import json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng = np.random.default_rng(3); random.seed(3)
S = 480
def terrain(seed):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (S // 8, S // 8))
    n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype('uint8')).resize((S, S), Image.BICUBIC)).astype(float) / 255
    g = np.zeros((S, S, 3)); g[..., 0] = 70 + 50 * n; g[..., 1] = 110 + 70 * n; g[..., 2] = 60 + 30 * n
    return Image.fromarray(g.clip(0, 255).astype('uint8'))
def house(d, x, y, w=46, h=34, c=(190, 80, 70)):
    d.rectangle((x, y, x + w, y + h), fill=c, outline=(40, 40, 40), width=2)
items = []; cls = [{'k': 0, 'name': 'No damage', 'color': '#2e9d62', 'key': '0'}, {'k': 1, 'name': 'Damaged', 'color': '#e8912d', 'key': '1'}, {'k': 2, 'name': 'Destroyed', 'color': '#d64545', 'key': '2'}, {'k': 9, 'name': 'Cannot assess', 'color': '#8a7f72', 'key': '9'}]
for i in range(1, 13):
    a = terrain(i); b = a.copy(); da, db = ImageDraw.Draw(a), ImageDraw.Draw(b); x, y = 217, 223
    house(da, x, y); kind = i % 3
    if kind == 0: house(db, x, y)
    elif kind == 1: house(db, x, y); db.polygon([(x - 40, y + 60), (x + 90, y + 10), (x + 100, y + 70)], fill=(150, 120, 90))
    else: db.ellipse((x - 70, y - 60, x + 120, y + 100), fill=(140, 112, 86))
    a.save('data/demo_%02d_before.png' % i); b.filter(ImageFilter.GaussianBlur(0.6)).save('data/demo_%02d_after.png' % i)
    items.append({'id': 'item%02d' % i, 'meta': 'synthetic demo', 'images': [{'label': 'Before', 'src': 'data/demo_%02d_before.png' % i}, {'label': 'After', 'src': 'data/demo_%02d_after.png' % i}]})
json.dump({'id': 'demo_item', 'mode': 'item', 'classes': cls, 'items': items}, open('projects/demo_item.json', 'w'), indent=1)
cells = []; ocls = [{'k': 0, 'name': 'No change', 'color': '#2e9d62', 'key': '0'}, {'k': 1, 'name': 'Change near object', 'color': '#e8912d', 'key': '1'}, {'k': 2, 'name': 'Removed', 'color': '#d64545', 'key': '2'}, {'k': 9, 'name': 'Exclude', 'color': '#8a7f72', 'key': '9'}]
for c in range(1, 5):
    a = terrain(100 + c); b = a.copy(); da, db = ImageDraw.Draw(a), ImageDraw.Draw(b); objs = []
    for k in range(8):
        x, y = int(rng.integers(30, S - 80)), int(rng.integers(30, S - 70)); house(da, x, y, 30, 22); gone = y > S // 2
        if not gone: house(db, x, y, 30, 22)
        else: db.rectangle((x - 8, y - 8, x + 40, y + 30), fill=(140, 112, 86))
        objs.append({'id': 'c%d_o%d' % (c, k), 'x': round((x + 15) / S, 4), 'y': round((y + 11) / S, 4)})
    a.save('data/cell%d_before.png' % c); b.save('data/cell%d_after.png' % c)
    cells.append({'id': 'cell%d' % c, 'meta': 'synthetic demo', 'images': [{'label': 'Before', 'src': 'data/cell%d_before.png' % c}, {'label': 'After', 'src': 'data/cell%d_after.png' % c}], 'objects': objs})
json.dump({'id': 'demo_objects', 'mode': 'objects', 'classes': ocls, 'items': cells}, open('projects/demo_objects.json', 'w'), indent=1)

# outlines demo: tree crowns on bare soil, some already outlined and some left to mark
r = np.random.default_rng(11)
img = Image.fromarray((np.array([176, 148, 118]) + r.normal(0, 7, (900, 900, 1))).clip(0, 255).astype('uint8')); d = ImageDraw.Draw(img); outl = []
for i, (cx, cy) in enumerate((x, y) for y in range(120, 900, 165) for x in range(120, 900, 165)):
    rad = int(r.integers(14, 58))
    d.ellipse((cx - rad + 12, cy - rad + 10, cx + rad + 12, cy + rad + 10), fill=(112, 96, 82))       # shadow
    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(78, 112, 58))
    for _ in range(rad * 3):
        a, q = r.uniform(0, 6.283), rad * r.uniform(0, 0.95); px, py = cx + q * np.cos(a), cy + q * np.sin(a)
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(int(r.integers(60, 120)), int(r.integers(95, 140)), 55))
    if i % 3:
        outl.append({'id': 't%d' % i, 'k': 0, 'pts': [[round(float(cx + rad * np.cos(a)) / 900, 4), round(float(cy + rad * np.sin(a)) / 900, 4)] for a in np.linspace(0, 6.283, 16, endpoint=False)]})
img.save('data/demo_trees.png')
tcls = [{'k': k, 'name': n, 'color': c, 'key': str(k + 1)} for k, (n, c) in enumerate((('Tree', '#ffe600'), ('Flowering tree', '#ff2fd0'), ('Small tree', '#00e5ff'), ('Something else', '#ff5a36'), ('Bund / grass ring', '#ffffff')))]
json.dump({'id': 'demo_outlines', 'mode': 'outlines', 'gsd': 0.02, 'classes': tcls, 'items': [{'id': 'orchard', 'meta': 'synthetic demo', 'images': [{'label': 'Orthomosaic', 'src': 'data/demo_trees.png'}], 'outlines': outl}]}, open('projects/demo_outlines.json', 'w'), indent=1)
