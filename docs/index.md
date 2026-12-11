# imaging-metadata-converter

Convert custom (vendor-specific) imaging acquisition metadata to common
metadata. Dict in, dict out — no file I/O, no CLI. Pure Python with no
dependencies: the mapper reads the model from its packaged index. Working
with the LinkML model itself (`ModelPaths`, the scripts) needs the `model`
extra (`linkml-runtime`).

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

The input is whatever metadata dict you already extracted from your file or
acquisition software; the output places the same information on the common
model.

## How it fits together

The model and the mapping rules are made once, and remade after a change
([Maintaining the model](maintaining.md)); every conversion then reads them
([How the mapping works](mapping.md)).

```mermaid
---
config:
  flowchart:
    subGraphTitleMargin:
      top: 12
      bottom: 24
---
flowchart LR
    %% The box titles get a margin below them, or the boxes inside overlap them; they are
    %% markdown strings, so they are sized as bold, and carry no icon, which is sized late.
    %% A subgraph's direction is ignored once one of its nodes links outside it:
    %% MADE's nodes link out, so it runs left to right as the chart does, and the
    %% links into RUN go to the subgraph as a whole, so it keeps its own direction.
    subgraph MADE["`**Model creation**`"]
        XSD[("<i class='fa fa-file-code fa-2x'></i><br/>LiMi schema,<br/>OME schema")]
        CONVERT["<i class='fa fa-gears fa-2x'></i><br/>convert to LinkML,<br/>extend for EM<br/>and provenance"]
        MODEL[("<i class='fa fa-sitemap fa-2x'></i><br/>imaging model")]
        INDEX["<i class='fa fa-list fa-2x'></i><br/>list every path,<br/>spelling and unit"]
        EXAMPLES[("<i class='fa fa-microscope fa-2x'></i><br/>vendor example<br/>files")]
        WRITE["<i class='fa fa-pen fa-2x'></i><br/>write rules for<br/>values not yet placed"]
        RULES[("<i class='fa fa-table-list fa-2x'></i><br/>mapping rules,<br/>combinations")]
    end

    subgraph RUN["`**Conversion**`"]
        direction TB
        IN[("<i class='fa fa-microscope fa-2x'></i><br/>vendor metadata")]
        UNWRAP["<i class='fa fa-box-open fa-2x'></i><br/>see through vendor wrappers"]
        PLACE["<i class='fa fa-arrows-to-dot fa-2x'></i><br/>place each value<br/>by rule, else by name"]
        JOIN["<i class='fa fa-link fa-2x'></i><br/>join vendor structures:<br/>Leica, EXIF, detectors"]
        COMBINE["<i class='fa fa-object-group fa-2x'></i><br/>combine values:<br/>dates, quantities"]
        FINISH["<i class='fa fa-spell-check fa-2x'></i><br/>write the model's spellings,<br/>record each value's source"]
        OUT[("<i class='fa fa-database fa-2x'></i><br/>common metadata<br/>+ SourceMap")]
    end

    XSD --> CONVERT
    CONVERT --> MODEL
    MODEL --> INDEX
    MODEL -- "model paths" --> WRITE
    EXAMPLES --> WRITE
    WRITE --> RULES
    INDEX -- "paths,<br/>spellings" --> RUN
    RULES -- "rules" --> RUN
    IN --> UNWRAP
    UNWRAP --> PLACE
    PLACE --> JOIN
    JOIN --> COMBINE
    COMBINE --> FINISH
    FINISH --> OUT

    %% model: blue; mapping rules: violet; metadata: orange
    linkStyle 0,1,2,3,6 stroke:#1565c0,stroke-width:3px,color:#0d47a1
    linkStyle 4,5,7 stroke:#7b1fa2,stroke-width:3px,color:#4a148c
    linkStyle 8,9,10,11,12,13 stroke:#ef6c00,stroke-width:3px,color:#e65100

    classDef data fill:#eceff1,stroke:#90a4ae,color:#263238
    classDef model fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef rules fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef step fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    classDef result fill:#e8f5e9,stroke:#3faa4a,stroke-width:3px,color:#1b5e20

    class XSD,EXAMPLES,IN data
    class CONVERT,MODEL,INDEX model
    class WRITE,RULES rules
    class UNWRAP,PLACE,JOIN,COMBINE,FINISH step
    class OUT result

    style MADE fill:#f5f5f5,stroke:#546e7a,stroke-width:2px,color:#263238
    style RUN fill:#fffaf3,stroke:#ef6c00,stroke-width:2px,color:#e65100
```

## Where to go next

- **[The model](model.md)** — browse the model interactively: every field, its
  range, whether it extends LiMi, and which source paths map to it.
- **[How the mapping works](mapping.md)** — the rule forms, matching by name,
  vendor wrappers, combinations, the vendor steps and the SourceMap, with
  examples.
- **[API reference](reference.md)** — `AcquisitionMetadataMapper`,
  `convert_metadata` and `ModelPaths`.

## Installation

```bash
pip install .
```

For development, plus the tests:

```bash
pip install -e .
python -m pytest tests
```

## Building these docs

```bash
pip install -e ".[docs]"
mkdocs serve
```
