# Paint and points modes

Two modes for training and testing pixel classifiers.

## Paint classes (`"mode": "paint"`)

Drag to paint examples of the active class. `E` is the eraser, `[` and `]` change the brush, Ctrl+Z undoes. Space-drag pans and the wheel zooms.

## Answer points (`"mode": "points"`)

Each item lists points in `objects` (fractions of width and height), as in object mode. The current point is ringed and centred; a class key answers it and moves to the next. Click a point to redo it. Points drawn at random give test labels that are not limited to the easy, clear examples.

## Checking proposed answers

Add `"prelabels": {"<point id>": <class k>}` to a points project to show a proposed answer on each point. `Enter` keeps it, a class key changes it. Progress counts checked points, and the points CSV has a `checked` column.

## Output

- Paint CSV: `item,class,class_name,radius,path` (radius as a fraction of image width; path is `x y;x y;...` in fractions)
- Points CSV: `item,point,x,y,class,class_name,checked`
- Export JSON also carries `strokes`. Import accepts both CSV and JSON.

Demo projects: `projects/demo_paint.json`, `projects/demo_points.json` (synthetic images).
