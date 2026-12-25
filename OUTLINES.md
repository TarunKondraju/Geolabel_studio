# Outline mode

`"mode": "outlines"` is for marking objects with their shape, such as tree crowns on an orthomosaic, and for correcting outlines made by a program.

## Marking

- **Circle (C):** drag from the centre of an object outwards.
- **Outline (N):** click each corner, then press Enter or click the first corner. Backspace removes the last corner.
- **Select (V):** click an outline, then press a class key to relabel it, drag a white corner to reshape it, or press Delete.
- Wheel zooms; right-drag or Space-drag pans; Ctrl+Z undoes.

## Project file

Starting outlines go in `items[].outlines` as `{"id": "t1", "k": 0, "pts": [[x, y], ...]}`, with x and y as fractions of image width and height. `gsd` (metres per image pixel), on the project or an item, adds areas in m2.

## Output

- Outline CSV: `item,outline,class,class_name,area_m2,points` (points as `x y;x y;...` in fractions; area is filled for the item on screen)
- Export JSON carries `outlines` for every item. Import accepts both.

Demo project: `projects/demo_outlines.json` (synthetic image).

## Marking your own image (example: ginger)

1. Put the image (JPG or PNG; crop or convert a GeoTIFF first) and a project file `ginger.json` in one folder:

```json
{"id": "ginger_plot1", "mode": "outlines", "gsd": 0.01,
 "classes": [{"k": 0, "name": "Ginger", "color": "#ffe600", "key": "1"},
             {"k": 1, "name": "Weed", "color": "#ff5a36", "key": "2"},
             {"k": 2, "name": "Other", "color": "#00e5ff", "key": "3"}],
 "items": [{"id": "plot1", "images": [{"label": "Ginger", "src": "plot1.jpg"}]}]}
```

2. Open `index.html`, press **Open project files** and select `ginger.json` and `plot1.jpg` together.
3. Pick a class (keys 1 to 3), then mark with **Circle** or **Outline**.
4. Press **Export JSON** (to reload later with Import) or **Export CSV**.

Set `gsd` to the ground size of one image pixel in metres, or remove it if unknown. Marks are saved in the browser under the project `id`.
