# Removal directions and loose pieces

These scripts calculate how each part comes off. They write the data for "Take apart" and "Remove step by step". Run them again after you change the shape or the place of a part.

Run each command in an empty work folder. `T` is the path of this folder.

1. Export the triangles: `blender -b land_cruiser_100_2006_us.blend -P T/dump.py -- parts.npz`
2. Find a free way for each part: `python -X utf8 T/move.py`
3. Add the directions that were set by hand: `python -X utf8 T/motion.py`
4. Find the loose pieces of each part: `python -X utf8 T/pieces.py`
5. Copy `motion.json` and `pieces.json` to `src/page`.
6. Find the side on which each bolt comes out: `python -X utf8 T/bolts.py`. This command writes `src/page/fast_dir.json`.

The list `T_` in `motion.py` holds the directions that were set by hand. The other directions come from the shapes in the model, not from Toyota.

On Windows, each worker loads the mesh data separately. Set LC_MOTION_JOBS to a smaller positive number such as 4 to limit the number of workers when memory is tight.
