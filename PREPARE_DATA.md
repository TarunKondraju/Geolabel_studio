# Preparing your own data

**Most of the time you need nothing from this page:** open `index.html`, press **Label my images**, and choose your JPG or PNG images. Use the script below for GeoTIFF orthomosaics that need cutting into tiles, hidden file names, or draft answers.

`prep_geolabel.py` turns images into a folder that GeoLabel Studio can open: JPG images (large ones cut into tiles) and a project file. It needs Python with Pillow (`pip install pillow`).

```
python prep_geolabel.py INPUT [INPUT2 ...] --out FOLDER --classes "A,B,C"
```

`INPUT` is an image or a folder of images. Extra inputs become side-by-side panels, matched in file-name order.

## Examples

Drone orthomosaic, outlining plants (`--gsd` is metres per pixel):

```
python prep_geolabel.py ortho.tif --out ortho_labels --classes "Crop,Weed,Other" --gsd 0.0137
```

Satellite before and after, one grade per image:

```
python prep_geolabel.py before after --out change_labels --classes "No damage,Damaged,Destroyed" --mode item
```

Camera photos, shrunk, in random order and with names hidden:

```
python prep_geolabel.py photos --out photo_labels --classes "Healthy,Yellowing,Dying" --mode item --max-side 1400 --blind
```

## Options

| Option | Use |
|---|---|
| `--mode` | `outlines` (default), `item`, `objects`, `boxes`, `paint` or `points` |
| `--tile 2000` | tile size for large images |
| `--max-side N` | shrink large photos |
| `--blind` | random order and names `p001`...; the key is saved beside the output folder |
| `--points FILE.csv` | columns `image,x,y,label` (pixels of the original image), needed for `objects` and `points` |
| `--prelabels FILE.csv` | columns `image,label`: draft grades to check in `item` mode |
| `--name NAME` | a second label set in the same folder |

## Then

Open `index.html`, press **Open project files**, and select the images together with one project `.json`.

Notes: use 8-bit colour images (export satellite bands as a colour composite first). Panels of large images must be aligned and the same size. An object on a tile edge appears in two tiles, so mark it once. Exported coordinates are relative to each tile; the tile names give the offsets.
