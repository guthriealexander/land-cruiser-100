# Land Cruiser 100: interactive 3D repair manual

An open 3D model of a 2006 US Toyota Land Cruiser 100 (UZJ100), with a web page that shows its systems, repairs and wiring.

![The model of the truck](docs/truck.webp)

The truck in the model has the 4.7 L 2UZ-FE engine with VVT-i, the A750F automatic transmission and AHC (hydraulic height control). It is a 2006 model that was built in 2005.

| Contents | Amount |
|---|---|
| Parts that you can select | 2,150 |
| Systems | 16 |
| Repairs, step by step in 3D | 85 |
| Electrical circuits | 96 |

On the page, you can take a part apart, remove it step by step, read what each wire does, and move, fold or take out the seats. The removal directions come from the shapes in the model and from workshop practice, not from Toyota. When a view shows only some parts, the rest of the truck stays in gray around them. A slider sets how strong it is. You can also open the moonroof, the rear quarter windows and the service covers, and **Undo hide** brings back the last part that you hid.

> **Warning:** Before you work on a truck, compare each step, torque and pin with the Toyota manual for your VIN. Wrong values can cause injury or damage. Airbags, brake pressure, AHC pressure, fuel and refrigerant are dangerous.

This is an independent project. It is not connected with Toyota.

## Changes in version 1.3.1

The engine bay now has a reshaped AHC reservoir, a smaller battery and tray, and a smaller main fuse box with its long edge across the truck. The intake duct has new bellows and clamps. The upper radiator hose follows a higher curve at the engine. The wiring highlights now reach the underside of the fuse box.

The battery position is approximate. Its center sits about 30 mm behind the estimate for the reference truck to leave space for the washer inlet and radiator support. The [fit checks](src/tests/scan_fit.py) cover the model’s clearances and connections.

## Changes in version 1.3.0

A scan of a 2006 Land Cruiser helped place the brake reservoir, the rear edge of the engine cover and the center dash controls. The revised model follows the brake lines and wiring to the new positions. The visible gap from the cover to the cowl lip is about 73 mm in the model. The firewall sits farther back. [See the fit checks](knowledge/ENGINE-FIT.md) for the measurements and their limits.

## Open the manual

**[Open the 3D manual in your browser](https://land-cruiser-100.guthriealexander.workers.dev/)**

There is nothing to download or install. The first load is about 30 MB.

### Use it without internet

**[Download the manual as one file](https://github.com/guthriealexander/land-cruiser-100/releases/latest/download/land-cruiser-100-manual.html)** (42 MB)

Double-click the file, and it opens in your browser. It needs no installation and no internet connection, so you can copy it to any computer.

### Open it from the project folder

You need [Python](https://www.python.org/downloads/) and a copy of this project. Click the green **Code** button at the top of this page, click **Download ZIP**, and unzip the file.

**Windows:** Double-click `Open manual.cmd` in the project folder. If Python is not found, install it again and select **Add python.exe to PATH**.

**Mac:**

1. Open the **Terminal** app. Type `python3` and a space, but do not press Return yet.
2. In Finder, open the project folder, then `src`, then `tools`. Drag `open_manual.py` into the Terminal window.
3. Click the Terminal window and press Return.

**Linux:** Run `python3 src/tools/open_manual.py` in the project folder.

The manual opens in your browser. Keep the terminal window open while you use it.

### Make the single file yourself

If you change the page or the model, run this command in the project folder to make the single file again:

```
python3 src/tools/make_single_file.py
```

On Windows, use `python` instead of `python3`. The command packs the finished page, the model and the 3D library into `land-cruiser-100-manual.html`.

## How accurate it is

The main body and frame points come from published dimensions. Other shapes come from drawings and photos, so they are estimates. Each part in the page shows its source and its tolerance. Do not make parts from this model without your own measurements.

Not every value has a source for 2006. [Open points](knowledge/OPEN-POINTS.md) lists the values that are not settled. The [model guide](knowledge/MODEL.md), the [interior guide](knowledge/INTERIOR.md) and the [engine position guide](knowledge/ENGINE-FIT.md) say what was compared with photos and drawings, and what is still an estimate.

The repair steps name the Toyota article that they come from, for example RM0000018DJ000X. This repository contains no manual pages and no links to copied manuals. You can read the articles in the [Toyota Technical Information System](https://techinfo.toyota.com/).

## What is in the folders

| Folder | Contents |
|---|---|
| `viewer` | The finished page and the compressed model |
| `knowledge` | Repairs, torques, wiring, trouble codes and part numbers as text and tables |
| `model` | The part list and the measured points |
| `src` | The Python code that builds the model in Blender, and the source of the page |

The full model as a GLB file and as a Blender file is in the [releases](../../releases). [CLAUDE.md](CLAUDE.md) explains how to build the page, the tables and the model.

## Help with corrections

If a value is wrong, open an issue. Give the correct value and its source, with the book, the page and the year. Do not upload manual pages, because they are under copyright.

## License

The code has the [MIT license](LICENSE). The model, the pictures and the texts have the [CC BY 4.0 license](LICENSE-CONTENT.md).
