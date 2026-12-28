# Land Cruiser 100: interactive 3D repair manual

An open 3D model of a 2006 US Toyota Land Cruiser 100 (UZJ100), with a web page that shows its systems, repairs and wiring.

![The model of the truck](docs/truck.webp)

The truck in the model has the 4.7 L 2UZ-FE engine with VVT-i, the A750F automatic transmission and AHC (hydraulic height control). It is a 2006 model that was built in 2005.

| Contents | Amount |
|---|---|
| Parts that you can select | 2,124 |
| Systems | 16 |
| Repairs, step by step in 3D | 85 |
| Electrical circuits | 92 |

On the page, you can take a part apart, remove it step by step, read what each wire does, and move, fold or take out the seats. The removal directions come from the shapes in the model and from workshop practice, not from Toyota. When a view shows only some parts, the rest of the truck stays in gray around them. A slider sets how strong it is.

> **Warning:** Before you work on a truck, compare each step, torque and pin with the Toyota manual for your VIN. Wrong values can cause injury or damage. Airbags, brake pressure, AHC pressure, fuel and refrigerant are dangerous.

This is an independent project. It is not connected with Toyota.

## Open the page

On Windows, install Python and double-click `Open manual.cmd`. On other systems, run this command in the project folder:

```
python src/tools/open_manual.py
```

The page then opens in your browser. The model and the repair texts work without an internet connection.

## How accurate it is

The main body and frame points come from published dimensions. Other shapes come from drawings and photos, so they are estimates. Each part in the page shows its source and its tolerance. Do not make parts from this model without your own measurements.

Not every value has a source for 2006. [Open points](knowledge/OPEN-POINTS.md) lists the values that are not settled.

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
