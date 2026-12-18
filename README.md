# imaging-metadata-converter

Convert custom (vendor-specific) imaging acquisition metadata to common metadata.

## Highlights

**Model creation**
- LiMi and OME schemas combined into one LinkML model
- Extended for electron microscopy (EM) and provenance
- Index of every model path, with its spellings and units
- Mapping rules for each vendor, written from example files
- Model can be browsed online, with each field's source paths

**Conversion**
- Reads through vendor-specific wrappers to the values inside
- Maps each value onto its place in the model, by rule
- Joins related vendor structures into single model entries
- Combines separate parts into dates and quantities
- Writes field names in the model's own spelling
- Records the source path of every converted value

## Overview

The target is the imaging model,
a LinkML model built from LiMi and extended with electron-microscopy and other imaging metadata.
Dict in, dict out. Pure Python with no dependencies: the mapper reads the model from its packaged index.
Working with the LinkML model itself (`ModelPaths`, the scripts) needs the `model` extra (`linkml-runtime`).

The model, and the metaseed profile made from it, are maintained here
(see Maintaining the model); they were developed in [imaging-metadata-consolidator](https://github.com/NL-BioImaging/imaging-metadata-consolidator),
which this repository replaces.

Documentation, with a browser for the whole model and a map of what the
converter produces: <https://nl-bioimaging.github.io/imaging-metadata-converter/>

## How it fits together

![The model and mapping rules, made once from the LiMi and OME schemas and vendor example files, and the
conversion of vendor metadata to common metadata and its SourceMap that reads them](docs/images/how_it_fits.png)

The diagram's source is in [docs/index.md](docs/index.md).

## Installation

```bash
pip install .
```

Converting metadata has no dependencies: the mapper reads the model from its
index (`models/model_index.json`). Working with the LinkML model itself
(`ModelPaths`, the scripts) needs the `model` extra, with `linkml-runtime`:

```bash
pip install ".[model]"
```

Or, for development (editable install plus the tests):

```bash
pip install -e ".[model]"
python -m pytest tests
```

## Quick start

### 1. Convert a metadata dict

```python
from imaging_metadata_converter import convert_metadata

custom = {
    'Make': 'Acme',
    'Model': 'Widget-1000',
    'Scan': {'ResolutionX': 1024, 'ResolutionY': 768},
}

common = convert_metadata(custom)
# {'Instrument': {'Manufacturer': 'Acme', 'Model': 'Widget-1000'},
#  'Pixels': {'SizeX': 1024, 'SizeY': 768},
#  'SourceMap': {'Instrument.Manufacturer': 'Make', 'Instrument.Model': 'Model',
#                'Pixels.SizeX': 'Scan.ResolutionX', 'Pixels.SizeY': 'Scan.ResolutionY'}}
```

`SourceMap` records the source path of every output field, so renamed and
collapsed keys stay recoverable from the output alone.

A value the model spells otherwise, listed as an alias of one of its
enumeration values, is written in the model's spelling: Leica's immersion
`"OIL"` as `Oil`, BigDataViewer's unit `"micron"` as `µm`. Its `SourceMap`
entry then records the source's spelling too:
`{"Source": "...Immersion", "SourceValue": "OIL"}`.

The input is whatever metadata dict you already extracted from your file or
acquisition software; the output is the same information placed on the common
model. Nested dicts and lists of dicts are walked recursively.

### 2. Reuse the mapper for many files

The model and mappings are parsed once per mapper instance, so create one
mapper and convert repeatedly rather than calling `convert_metadata` in a
tight loop:

```python
import json
from pathlib import Path

from imaging_metadata_converter import AcquisitionMetadataMapper

mapper = AcquisitionMetadataMapper()

for path in Path('examples').glob('*.json'):
    custom = json.loads(path.read_text(encoding='utf-8'))
    common = mapper.convert_metadata(custom)
    print(path.name, sorted(common))
```

### 3. Use your own model or mappings

```python
mapper = AcquisitionMetadataMapper(
    schema_file='my_model.yaml', mappings_file='my_mappings.json',
    combinations_file='my_combinations.json')
```

Each argument accepts a file path; omitting one uses the packaged file. The
model is a LinkML model like `models/imaging.yaml` (reading one needs the
`model` extra), or its index (`models/model_index.json`, the default).

### 4. Where an image is in space

```python
from imaging_metadata_converter.spatial import spatial_metadata
from imaging_metadata_converter.units import normalise

spatial = spatial_metadata(convert_metadata(custom))
# {'pixel_size': {'x': ..., 'y': ...}, 'position': {...}, 'rotation': ..., 'stage_rotation': ...}
normalise(1.5, 'mm', 'µm')    # 1500.0
```

`spatial_metadata` reads the pixel size and position (µm), and the image's and
the stage's rotation (degrees), from the mapped metadata; `normalise` converts
any length or angle by the model's units, by symbol or alias.

## Examples

`examples/` holds real acquisition metadata from a range of instruments, used
by `tests/test_examples.py` and handy as input while extending the mappings:

| Example | Source |
| --- | --- |
| `Cikteq SEM4000x Automap.json` | Cikteq SEM4000x (Automap) |
| `Cikteq SEM4000x Normal.json` | Cikteq SEM4000x (Normal) |
| `Delmic FAST-EM.json` | Delmic FAST-EM |
| `EMSIS Xarosa.json` | EMSIS Xarosa |
| `TFS Phenom Pharos.json` | Thermo Fisher Phenom Pharos |
| `TFS TALOSF.json`, `TFS TALOSF 2.json` | Thermo Fisher Talos F |
| `TFS Aquilos.json` | Thermo Fisher Aquilos cryo-FIB/SEM ([EMPIAR-10847](https://www.ebi.ac.uk/empiar/EMPIAR-10847/)) |
| `TFS Helios G4 PFIB.json` | Thermo Fisher Helios G4 PFIB, cryo plasma FIB/SEM ([EMPIAR-11414](https://www.ebi.ac.uk/empiar/EMPIAR-11414/)) |
| `TFS Helios G4 PFIB ion beam.json` | Thermo Fisher Helios G4 PFIB, an argon ion-beam image ([fibsem](https://github.com/DeMarcoLab/fibsem), MIT) |
| `TFS Helios G4 PFIB CXe.json` | Thermo Fisher Helios G4 PFIB CXe, Auto Slice & View with drift-corrected frame integration ([tomo_mapper](https://github.com/kit-data-manager/tomo_mapper), Apache-2.0) |
| `TFS Helios G4 UX.json` | Thermo Fisher Helios G4 UX, beam deceleration on ([Zenodo 5215574](https://zenodo.org/records/5215574), CC BY 4.0) |
| `TFS Helios NanoLab 600i.json` | FEI Helios NanoLab 600i ([Zenodo 20342808](https://zenodo.org/records/20342808), CC BY 4.0) |
| `TFS Inspect F.json` | FEI Inspect F ([Zenodo 5000611](https://zenodo.org/records/5000611), CC0) |
| `TFS Apreo.json` | Thermo Fisher Apreo ([HEU-MatCHMaker DataDocumentation](https://github.com/HEU-MatCHMaker/DataDocumentation), MIT) |
| `TFS Scios 2.json` | Thermo Fisher Scios 2, with multi-GIS sections ([NexusLIMS](https://github.com/datasophos/NexusLIMS) test file, MIT) |
| `Zeiss Supra55 Fibics ATLAS.json` | Zeiss Supra55 (Fibics ATLAS) |
| `Zeiss Crossbeam540 Fibics ATLAS3D.json` | Zeiss Crossbeam 540 FIB-SEM (Fibics Atlas 3D; [EMPIAR-10819](https://www.ebi.ac.uk/empiar/EMPIAR-10819/)) |
| `Zeiss Gemini.json` | Zeiss Sigma 300 with a Gemini column (SmartSEM) |
| `Zeiss Ultra55.json` | Zeiss Ultra 55 (SmartSEM; [HEU-MatCHMaker DataDocumentation](https://github.com/HEU-MatCHMaker/DataDocumentation), MIT) |
| `Gatan 3View Zeiss SEM.json` | Gatan 3View serial block-face SEM on a Zeiss SEM, the DM4 tags of one slice ([EMPIAR-10094](https://www.ebi.ac.uk/empiar/EMPIAR-10094/), CC0; the depositor's e-mail address removed) |
| `ome-tiff.json` | OME-TIFF derived metadata |
| `dicom.json` | DICOM (dummy patient data) |
| `lif_metadata.json`, `lif_tilescan_metadata.json` | Leica LIF (LAS X) |
| `lif_sp5_metadata.json` | Leica LIF (LAS AF, a TCS SP5) |
| `lif_lmd7_metadata.json` | Leica LIF (LMD7 laser microdissection) |
| `MD ImageXpress Pico.json` | Molecular Devices ImageXpress Pico, from its experiment database (CellReporterXpress), as [biomero-converter](https://github.com/NL-BioImaging/biomero-converter) reads it |
| `Sartorius Incucyte S3.json` | Sartorius Incucyte S3, from an Incucyte archive's `Diag.log` and `Acq.xml`, as [biomero-converter](https://github.com/NL-BioImaging/biomero-converter) reads it |
| `platy_tomography.json` | BigDataViewer (SpimData) tomography |
| `svs_metadata.json` | Aperio SVS |

`output/` holds what the converter makes of each, as YAML, written by
`scripts/convert_examples.py`.

## How mapping works

Each source value is placed by a rule in `mappings/mappings.json`, else where
its path's end names a model path (an OME-derived source's `Pixels.SizeX`);
`mappings/combinations.json` builds values from several (a date from its
date, time and zone), and a few vendor steps join what a source spreads over
its structure (Leica's sequential channels, a detector's settings for the
image). A value is never written over another: where its target is taken, it
stays at its source path, as does every value no rule or model path names,
and the output's `SourceMap` names the source of every value, so nothing is
lost and every value can be traced.

```json
"Beam.WD": "Image.ElectronBeamSettings.WorkingDistance.Value",
"PixelSpacing[0]": {"target": "Pixels.PhysicalSizeY", "unit": "mm"},
"Vacuum.*": "Instrument.Vacuum"
```

[How the mapping works](https://nl-bioimaging.github.io/imaging-metadata-converter/mapping/)
(`docs/mapping.md`) describes it in full, with examples: model paths, every
form of rule, matching by name, vendor wrappers, combinations, the vendor
steps and the SourceMap.

## The model

`models/imaging.yaml` is LiMi as a LinkML model, importing
`imaging_extension.yaml` (metadata beyond LiMi, mostly electron microscopy),
`imaging_provenance.yaml` (`Property`, `SourceFile`, `SourceMapping`) and
`imaging_units.yaml` (the unit enumerations). `ModelPaths` reads it into the
dotted paths the mapper uses:

```python
from imaging_metadata_converter import ModelPaths

tree = ModelPaths().tree()
tree['Pixels']['PhysicalSizeX']
# 'PositiveFloat'
```

Every leaf's value is its range: a type (`string`, `float`, `datetime`, ...),
an enumeration (`UnitsLength`, ...) or, for a reference, the class it refers
to. The ranges are **descriptive, not enforced**: the mapper matches on paths
only, never validates a value against its range and never coerces one, so
whatever the source held is written through unchanged (combinations aside).

The [model page](https://nl-bioimaging.github.io/imaging-metadata-converter/model/)
of the documentation browses every path, flags the ones the extensions add
and the ones a mapping rule targets, and describes where the model comes from;
[how the mapping works](https://nl-bioimaging.github.io/imaging-metadata-converter/mapping/)
describes, with examples, how a source's values reach them.

## Data files

- `src/imaging_metadata_converter/models/imaging.yaml` and its imports - the
  imaging model (see The model).
- `src/imaging_metadata_converter/mappings/mappings.json` - source field to
  model field mappings.
- `src/imaging_metadata_converter/mappings/combinations.json` - values built
  from others (see Combinations).

## Maintaining the model

Outside the package, `scripts/` holds the tools the model is maintained with;
[Maintaining the model](https://nl-bioimaging.github.io/imaging-metadata-converter/maintaining/)
in the documentation describes them in full.

- `scripts/linkml_converter.py` - converted the LiMi XSD (`reference/`) into
  the model, once; the model is edited by hand since, so it refuses to
  overwrite it without `--force`. Kept for comparing a future LiMi XSD.
- `scripts/model_index.py` - writes the model index
  (`src/imaging_metadata_converter/models/model_index.json`), what the mapper
  uses of the model; rerun it after a change to the model.
- `scripts/metaseed_generator.py` - generates the metaseed profile
  `profile/imaging.metaseed.yaml` (`imaging` 2.3; 1.1 is published on the
  metaseed Hub) from the model; rerun it after a change to the model.
- `scripts/dataset_exporter.py` - exports each example as a metaseed dataset
  of the profile into `export/`, with every value the model has no field for
  kept as a `Property` record.
- `scripts/model_fit.py` - how well each example can be expressed in the
  model, from its dataset in `export/`: whether the output keeps and traces
  every input value (100% each), the source keys covered by a rule or
  automatically, and the ones not covered, with why. `analyse()` returns
  these statistics for any conversion, `analyse_metadata()` for a source dict
  (also the docs' Model fit page).

The tests check that `profile/` and `export/` are up to date and lose no
data; the tests of the XSD conversion need `linkml` and those validating
`export/` with metaseed need `metaseed`, and are skipped without them.

## Documentation

The documentation site is built with MkDocs from `docs/` and published to
GitHub Pages on every push to `main`. To build it locally:

```bash
pip install -e ".[docs]"
mkdocs serve
```

Nothing on the model pages is stored in the repository. The MkDocs hook
`scripts/docs_data.py` reads the packaged model and mappings as the site is
built: it writes the JSON the model browser fetches (`data/model.json`,
`added.json`, `mappings.json`, `details.json`) into the site, fills in the model's counts on
`model.md`, and the examples' fit on `model-fit.md`. A new version of the model files or an edited
`mappings.json` shows up on the next build, with nothing to regenerate.

## Use of AI

Generative AI coding assistants were used in developing this software, including tests and documentation.
All changes are directed and approved by a maintainer, and checked by automated tests where applicable.

## License

[MIT]


[MIT]: http://opensource.org/licenses/MIT
