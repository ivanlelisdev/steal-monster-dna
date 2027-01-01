# Base Evolution V03

Editable two-tube entrance studies built directly on V02. Each scene records its source filename, hash and original object count. Review.jpg shows all levels. Compare sheets show the concept, V02 and V03 from left to right. The scenery and camera-facing accents are for front-view review. No gameplay exports or registry changes.

Rebuild from this folder with sibling v02 present using Blender 5.3.1 and OptiX. Back up manual V03 edits first because generation replaces the selected levels.

    blender -b --factory-startup --python-exit-code 1 -P refine.py -- 48 1 2 3 4 5 6 7 8 9 10 11 12
    blender -b --factory-startup --python-exit-code 1 -P verify.py
    python review.py

Review uses Pillow and Arial Bold on Windows.
