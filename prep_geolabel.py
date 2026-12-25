"""Prepare images for GeoLabel Studio (satellite, drone or camera).

  python prep_geolabel.py INPUT [INPUT2 ...] --out FOLDER --classes "A,B,C"
  INPUT is an image or a folder of images. Extra INPUTs become side-by-side panels (e.g. before, after).

Optional
  --max-side 1400     shrink large camera photos
  --blind             random order, names replaced by p001..., key saved beside the output folder
  --points FILE.csv   columns image,x,y[,label]  (x,y in pixels of the original image) for objects/points mode
  --prelabels FILE.csv  columns image,label  draft answers to check, item mode
  --name NAME         second project (other classes) in the same folder
"""
import argparse, csv, json, os, random
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff")
COLOURS = ["#ffe600", "#ff5a36", "#00e5ff", "#ff2fd0", "#4cc38a", "#ffffff", "#8a7fff", "#f0a15e", "#8a7f72"]

a = argparse.ArgumentParser()
a.add_argument("inputs", nargs="+")
a.add_argument("--out", required=True)
a.add_argument("--classes", required=True, help="comma-separated, up to 9")
a.add_argument("--mode", default="outlines", choices=["outlines", "item", "paint", "boxes", "objects", "points"])
a.add_argument("--gsd", type=float, help="metres per pixel (leave out for camera photos)")
a.add_argument("--tile", type=int, default=2000)
a.add_argument("--max-side", type=int)
a.add_argument("--blind", action="store_true")
a.add_argument("--points")
a.add_argument("--prelabels")
a.add_argument("--name")
args = a.parse_args()

def files(p):
    return sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(EXT)) if os.path.isdir(p) else [p]

panels = [files(p) for p in args.inputs]
if len({len(p) for p in panels}) != 1:
    raise SystemExit("Each input must hold the same number of images.")
names = [n.strip() for n in args.classes.split(",") if n.strip()]
if len(names) > 9:
    raise SystemExit("Use at most 9 classes.")
if args.mode in ("objects", "points") and not args.points:
    raise SystemExit("objects and points modes need --points")

def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def key_of(label):
    label = (label or "").strip()
    if not label:
        return None
    if label in names:
        return names.index(label)
    if label.isdigit() and int(label) < len(names):
        return int(label)
    raise SystemExit("Unknown label in CSV: " + label)

def stem_of(p):
    return os.path.splitext(os.path.basename(p))[0]

known = {stem_of(f) for f in panels[0]}
marks, drafts, pre, keymap = {}, {}, {}, []
for row in read(args.points) if args.points else []:
    marks.setdefault(stem_of(row["image"]), []).append((float(row["x"]), float(row["y"]), key_of(row.get("label"))))
for row in read(args.prelabels) if args.prelabels else []:
    drafts[stem_of(row["image"])] = key_of(row["label"])
for s in list(marks) + list(drafts):
    if s not in known:
        raise SystemExit("CSV names an image that is not in the input: " + s)

groups = list(zip(*panels))
if args.blind:
    random.Random(11).shuffle(groups)
os.makedirs(args.out, exist_ok=True)
project_id = args.name or os.path.basename(os.path.abspath(args.out))
items, seen, npoint = [], set(), 0
for group in groups:
    images = [ImageOps.exif_transpose(Image.open(f)).convert("RGB") for f in group]
    stem = stem_of(group[0])
    scale = min(1.0, args.max_side / max(images[0].size)) if args.max_side else 1.0
    if scale < 1:
        images = [i.resize((round(i.width * scale), round(i.height * scale))) for i in images]
    tiled = max(max(i.size) for i in images) > args.tile
    if tiled and len({i.size for i in images}) != 1:
        raise SystemExit("Large panels differ in size (align and crop them first): " + ", ".join(group))
    W, H = images[0].size
    for y in range(0, H, args.tile):
        for x in range(0, W, args.tile):
            box = (x, y, min(x + args.tile, W), min(y + args.tile, H))
            tiles = [i.crop(box) for i in images] if tiled else images
            if not any(t.getbbox() for t in tiles):   # all black: no data
                continue
            tid = stem if not tiled else f"{stem}_x{x}_y{y}"
            if tid in seen:
                raise SystemExit("Two images share the name " + stem)
            seen.add(tid)
            if args.blind:
                keymap.append([f"p{len(items) + 1:03d}", tid])
                tid = keymap[-1][0]
            entry = []
            for k, t in enumerate(tiles):
                src = f"{tid}_p{k + 1}.jpg" if len(tiles) > 1 else f"{tid}.jpg"
                t.save(os.path.join(args.out, src), quality=92)
                label = os.path.basename(os.path.normpath(args.inputs[k])) if len(tiles) > 1 else ("Photo" if args.blind else tid)
                entry.append({"label": label, "src": src})
            item = {"id": tid, "images": entry}
            if args.mode in ("objects", "points"):
                item["objects"] = []
                tw, th = box[2] - box[0], box[3] - box[1]
                for px, py, k in marks.get(stem, []):
                    fx, fy = (px * scale - box[0]) / tw, (py * scale - box[1]) / th
                    if 0 <= fx < 1 and 0 <= fy < 1:
                        npoint += 1
                        item["objects"].append({"id": f"o{npoint}", "x": round(fx, 5), "y": round(fy, 5)})
                        if k is not None:
                            pre[f"o{npoint}"] = k
                if not item["objects"]:
                    continue
            elif drafts.get(stem) is not None:
                pre[tid] = drafts[stem]
            items.append(item)
project = {"id": project_id, "mode": args.mode,
           "classes": [{"k": i, "name": n, "color": COLOURS[i], "key": str(i + 1)} for i, n in enumerate(names)],
           "items": items}
if args.gsd:
    project["gsd"] = args.gsd / (min(1.0, args.max_side / max(Image.open(panels[0][0]).size)) if args.max_side else 1.0)
if pre:
    project["prelabels"] = pre
if keymap:
    with open(os.path.abspath(args.out) + "_PRIVATE_map.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["id", "original"]] + keymap)
with open(os.path.join(args.out, project_id + ".json"), "w", encoding="utf-8") as f:
    json.dump(project, f, indent=1)
print(len(items), "items written to", args.out)
