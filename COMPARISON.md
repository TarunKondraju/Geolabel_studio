# GeoLabel Studio compared with other labelling software

Summary written from the tools' public documentation as known to the author in late 2026. Check each vendor's current page before citing; features and licences change.

| Tool | Type and licence | Setup | Strong at | Before/after synchronised panels | Keystroke grading of whole items | Grade many pre-located objects by drag box |
|---|---|---|---|---|---|---|
| **GeoLabel Studio** | single HTML file, MIT | none | fast triage labels, multi-panel comparison | yes, built in | yes | yes |
| CVAT | open source (MIT), self-hosted or cloud | Docker server | polygons, masks, tracks, video, team workflows, QA | no native multi-temporal pair view | partly (tags) | no |
| Label Studio (Community) | open source (Apache-2.0), self-hosted | Python or Docker server | configurable templates for text, image, audio, time series | possible by template, no synced zoom | yes via choices | no |
| LabelMe | open source desktop/web | Python install | polygon annotation | no | no | no |
| Labelbox | commercial SaaS | account | managed teams, model-assisted labelling, QA | limited | yes | no |
| Roboflow Annotate | commercial SaaS with free tier | account | detection datasets, model training loop | no | partial | no |
| Supervisely | commercial platform | account or self-host | large annotation projects, plugins | partial | partial | no |
| QGIS with plugins | open source (GPL) | desktop GIS | georeferenced vectors, full GIS context | possible with linked canvases | no | via attribute edits |
| Collect Earth Online (OpenForis) | open source, hosted | account | plot-based land-cover interpretation on imagery | partial | yes | plot-based |

## Where GeoLabel Studio fits

- **Use it for** reference labelling of change and damage: look at before and after, press a key, move on. Also for grading many buildings in one scene.
- **Use CVAT, Label Studio or a commercial platform instead** for polygon or mask annotation, video, multi-user assignment, review workflows and audit trails.
- **Use QGIS or Collect Earth** when labels must be georeferenced vectors or sampled on a plot design.

## Honest limits of GeoLabel Studio

- Single user; no accounts, task assignment or reviewer workflow.
- Works on image crops, not georeferenced rasters or tiled maps.
- Boxes only for drawing; no polygons or masks.
- Labels live in the browser until exported; export regularly.
- Inter-rater statistics are not built in; export each rater's CSV and compute kappa elsewhere.
