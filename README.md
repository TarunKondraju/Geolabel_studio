# GeoLabel Studio

A single-file, browser-based labelling tool for remote-sensing and other image interpretation. No server, no account, no install: open `index.html` (or serve the folder) and label.

Built to produce reference labels for flood-damage mapping from before/after satellite imagery, and general enough for any multi-panel image task.

## Features

- **Any number of synchronised panels** per item (before, after, radar, overlay); wheel zoom and Space-drag pan move together.
- **Three modes**
  - *Item*: grade a whole item with one keystroke (for example none, damaged, destroyed).
  - *Objects*: drag a box to grade every pre-located object (such as building centres) inside it; different grades in different parts of one scene.
  - *Boxes*: draw bounding boxes in the active class.
- **Project = one JSON manifest**: classes, colours, keys, items, image paths, optional object positions and pre-labels.
- **Autosave** in the browser, undo, notes, filter by unlabelled, search by id.
- **Export / import** CSV and JSON.
- Data stay on your computer.

## Quick start

```
python -m http.server 8000
# open http://localhost:8000/index.html
```

Or open `index.html` and use *Open project files* (or drag a manifest plus its images onto the page).

## Manifest

```json
{
  "id": "my_project",
  "mode": "item",
  "classes": [{"k": 0, "name": "No damage", "color": "#2e9d62", "key": "0"}],
  "items": [{"id": "a001", "meta": "site A",
             "images": [{"label": "Before", "src": "data/a001_before.png"},
                        {"label": "After",  "src": "data/a001_after.png"}],
             "objects": [{"id": "o1", "x": 0.52, "y": 0.47}]}]
}
```

`objects` coordinates are fractions of image width and height and are used in *objects* mode. See `projects/` and regenerate the synthetic demo with `python make_demo.py`.

## Output

- Item mode: `item,class,class_name,note`
- Objects mode: `item,object,class,class_name`
- Boxes mode: `item,class,class_name,x0,y0,x1,y1` (fractions)

## Citation

See `CITATION.cff` (GitHub's "Cite this repository" button). The application is described in: Kondraju, T.T. Open-data Geo-AI for building-damage mapping of three Himalayan glacier and rock-ice flood cascades in Nepal, 2025 to 2026 (in preparation).

## Licence

MIT. Imagery you label is subject to its own licence; this repository ships only synthetic demo images.

See [COMPARISON.md](COMPARISON.md) for how it relates to other labelling tools.
