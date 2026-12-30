# Project notes

This file helps people and coding assistants who work on the project. [README.md](README.md) describes the project itself.

## Answer a repair question

1. Build the search index once, as described in "Build the tables".
2. Search it: `python -X utf8 knowledge/search.py "front brake pads"`. `-k` limits the search to one kind: `repair`, `symptom`, `code`, `circuit`, `part`, `check` or `system`. `-f` prints the full text.
3. Read `knowledge/OPEN-POINTS.md` for values that are not settled.
4. Name the source of each value. If no file gives the value, say so. Never guess a torque, a pin, a wire color or a part number.
5. Give the safety warning of the system before the steps.

Grade A is 2006 US factory evidence. Grade B is earlier or related evidence. Grade C is another market. Grade D is general guidance.

## Rules for changes

- Put no manual pages, manual text or listing photos in this repository. Write each repair step in your own words.
- Do not link to sites that share copies of manuals. Name the article number, the book and the page.
- If you change a repair, also change its source in `src/page/proc.json`.
- If you add a close-up view to `src/page/inspect.txt`, also add its key to `src/page/views.txt`.

## Build the page

```
python -X utf8 src/page/assemble.py
```

The command puts `src/page/shell.html` and the `.txt` file of each system together in `viewer/index.html`. With `test`, it also writes `viewer/_t.html` for the scripts in `src/tests`.

The model on the page has three files. `outside.glb.gz` comes first, so the truck can turn early. The other two follow. To make them again after a model change, put `parts.glb` and `parts2.glb` in `viewer`. The release has both files.

The files `motion.json`, `pieces.json` and `fast_dir.json` in `src/page` hold the removal directions, the loose pieces and the bolt sides. If you change the shape of a part, make them again as described in `src/tools/motion/README.md`.

## Test the page

Run `python -X utf8 src/page/assemble.py test`, serve the `viewer` folder and open `_t.html?clock=1`. When the model is there, load one script from `src/tests` in the page. For doors, glass and covers, use `access_test.js`, `cargo_test.js`, `visibility_test.js`, `pointer_test.js` and `fit_test.js`.

## Build the tables

You need Node.js and Python. Make the `out` folder first if it is not there.

```
node src/knowledge/dump_page.mjs out/dump.json
python -X utf8 src/knowledge/build_index.py out/dump.json
```

These commands write the tables in `knowledge` and the search index `knowledge/index.db`.

## Build the 3D model

You need Blender, Node.js, Python and a Bash shell. The scripts were used only on Windows with Git Bash. They look for Blender in `C:\Tools\Blender\current`, so change this path if yours is different.

1. Run `bash src/tools/realtime.sh 1`. Read `joints.txt` and `overlaps.txt` in `out/tmp/rt-1`, and correct the errors first.
2. Run `bash src/tools/realtime.sh 1 export`. This writes the Blender file, the GLB files and the part list.
3. Build the page and the tables.

Coordinates are in millimeters from the front axle. x goes to the rear, y to the left and z up. The part data is in `src/lc_parts.py`, `src/ids.py` and `src/lc_torque.py`.

## Put the page on Cloudflare

```
npx wrangler@4 deploy
```

`wrangler.jsonc` names the worker. Change the name if you use your own account.
