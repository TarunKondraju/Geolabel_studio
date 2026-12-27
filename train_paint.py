"""Train a pixel classifier from GeoLabel paint strokes and draw its result on every image.

usage: python train_paint.py project.json labels.csv --out results
Needs numpy, opencv-python, scikit-learn and joblib.

Each image is left out in turn and classified by a model trained on the others, so the
printed scores are for images the model has not seen painted.
"""
import argparse, csv, json, os
import cv2, joblib, numpy as np
from sklearn.ensemble import RandomForestClassifier

PER_STROKE = 150            # pixels sampled from each stroke, so that long strokes do not dominate


def features(bgr):
    f = bgr.astype(np.float32)
    total = f.sum(2) + 1
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hue, sat, val = hsv[..., 0] * np.pi / 90, hsv[..., 1], hsv[..., 2]
    out = [f[..., 2] / total, f[..., 1] / total, f[..., 0] / total,
           (2 * f[..., 1] - f[..., 2] - f[..., 0]) / total, np.cos(hue), np.sin(hue), sat, val]
    for size in (9, 31):    # colour and roughness of the neighbourhood
        mean = cv2.blur(val, (size, size))
        out += [mean, np.sqrt(np.maximum(cv2.blur(val * val, (size, size)) - mean * mean, 0)), cv2.blur(sat, (size, size))]
    return np.dstack(out).astype(np.float32)


def painted(rows, shape):
    """One mask per stroke, in drawing order; the eraser removes from earlier strokes."""
    h, w = shape
    strokes = []
    for r in rows:
        pts = np.array([[float(v) for v in p.split()] for p in r['path'].split(';')]) * (w, h)
        pts = np.round(pts).astype(np.int32)
        width = max(1, int(round(2 * float(r['radius']) * w)))
        m = np.zeros(shape, np.uint8)
        cv2.polylines(m, [pts], False, 1, width)
        cv2.circle(m, tuple(int(v) for v in pts[0]), max(1, width // 2), 1, -1)
        if r['class'] == 'erase':
            for _, earlier in strokes:
                earlier[m > 0] = 0
        else:
            strokes.append((int(r['class']), m))
    return strokes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('project')
    ap.add_argument('labels')
    ap.add_argument('--out', default='paint_results')
    a = ap.parse_args()
    project = json.load(open(a.project, encoding='utf-8'))
    rows = list(csv.DictReader(open(a.labels, encoding='utf-8')))
    names = {c['k']: c['name'] for c in project['classes']}
    colour = {c['k']: tuple(int(c['color'][i:i + 2], 16) for i in (5, 3, 1)) for c in project['classes']}
    root = os.path.dirname(os.path.abspath(a.project))
    os.makedirs(a.out, exist_ok=True)

    rng = np.random.default_rng(0)
    data, paths = {}, {}
    for item in project['items']:
        paths[item['id']] = os.path.join(root, item['images'][0]['src'])
        mine = [r for r in rows if r['item'] == item['id']]
        if not mine:
            continue
        img = cv2.imread(paths[item['id']])
        feat = features(img)
        xs, ys = [], []
        for k, m in painted(mine, img.shape[:2]):
            v, u = np.nonzero(m)
            if len(v):
                pick = rng.choice(len(v), min(PER_STROKE, len(v)), replace=False)
                xs.append(feat[v[pick], u[pick]])
                ys.append(np.full(len(pick), k))
        if xs:
            data[item['id']] = (np.vstack(xs), np.concatenate(ys))

    def forest(ids):
        model = RandomForestClassifier(200, min_samples_leaf=5, class_weight='balanced', n_jobs=-1, random_state=0)
        return model.fit(np.vstack([data[i][0] for i in ids]), np.concatenate([data[i][1] for i in ids]))

    truth, guess = [], []
    everything = forest(list(data))
    for item in project['items']:
        i = item['id']
        others = [j for j in data if j != i]
        model = forest(others) if i in data and others else everything
        if i in data:
            truth.append(data[i][1])
            guess.append(model.predict(data[i][0]))
        img = cv2.imread(paths[i])
        feat = features(img)
        label = model.predict(feat.reshape(-1, feat.shape[2])).reshape(img.shape[:2])
        shade = img.copy()
        for k in names:
            shade[label == k] = colour[k]
        cv2.imwrite(os.path.join(a.out, i + '.jpg'), np.hstack([img, cv2.addWeighted(img, 0.45, shade, 0.55, 0)]))

    truth, guess = np.concatenate(truth), np.concatenate(guess)
    keys = sorted(names)
    print('images painted:', len(data), '  sampled pixels:', len(truth))
    print('rows: painted class, columns: predicted (% of row)')
    print(' ' * 12 + ''.join('%10s' % names[k][:9] for k in keys))
    for k in keys:
        n = (truth == k).sum()
        if n:
            print('%-12s' % names[k][:11] + ''.join('%10.0f' % (100 * ((truth == k) & (guess == j)).sum() / n) for j in keys))
    joblib.dump({'model': everything, 'classes': names}, os.path.join(a.out, 'model.joblib'))


if __name__ == '__main__':
    main()
