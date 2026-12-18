# Known issues and TODO

Carried over from imaging-metadata-consolidator (2026-09-29), which this repository replaces.

## Known issues

### Hub state

Published on the Hub (account j.j.m.defolter@amsterdamumc.nl): profile `imaging` 0.1, 0.2, 1.0 (model
1.0.0, 2026-09-28) and 1.1 (= `profile/imaging.metaseed.yaml`, model 1.1.0, published by the user
2026-09-30); the account holds no datasets. After a change to the model: regenerate (`python scripts/model_index.py`, `python scripts/metaseed_generator.py`), run
metaseed's compatibility check against the last published version (see "Profile versions"), bump the
version, and push and publish again.

1.1 adds, compatibly with 1.0: `Instrument.CatalogNumber`, the detector extension fields
(DetectorExtension: Inserted, Enabled, ExposureTime, Binning, angles, CollectionAngleRange, EDS times,
rates and energies), ElectronOpticsSettings.Aperture (class ElectronAperture), Condenser1/2,
ScanSettings.LineInterlacing, the class QuantityRange, and "Oil" in the immersion enumeration. The
model's `id` and `imaging:` prefix moved with it from the consolidator's URL to this repository's
(https://github.com/NL-BioImaging/imaging-metadata-converter/models/imaging), as planned (user,
2026-09-29); in the profile that is only its description.

Generated, not yet published (2026-10-09): profile `imaging` 2.0 = `profile/imaging.metaseed.yaml`, model
2.0.0. It takes in 1.2 (generated 2026-10-01, never published), which added Pixels.TimePoints (a QuantityRange:
a source's first and last time-point index) compatibly with 1.1; the immersion aliases DRY, OIL and WATER
are the model's, not the profile's. 2.0 moves the stage off the hardware (see "Profile versions").
Generated, not yet published (2026-12-17): profile 2.1 = model 2.1.0, compatible with 2.0 (metaseed's
compare_specs: required bump minor): EM values for five enumerations, ElectronBeamSettings.LandingEnergy and
Image.IonBeamSettings (Aperture, AccelerationVoltage, Current).

imaging-metadata-consolidator stays archived, read-only and public (user, 2026-09-30): profile 1.0 and
model 1.0.0 name its URL, and the retired pieces (schema.json, schema.extended.json, ProfileConverter)
live in its history.

### Profile versions

metaseed's compatibility check is `metaseed.specs.compare.compare_specs(old, new)`, the check behind the
Hub's "Breaking changes"; run it before publishing a new version.
- 0.1 -> 0.2: no breaking change (required bump minor). 0.2 adds the LiMi tiers: every field gets the higher
  LiMi tier of the field and its class (1 required, 2 recommended, 3 and MechanicalCalibration's 4
  optional), and the XSD's `required` holds only at tier 1; untiered fields (extension, provenance) keep
  theirs. A first 0.2 re-keyed StageLabel and MicroscopeTableSettings; the generator now keeps metaseed's
  inferred identifier (see "Generated metaseed profile").
- 0.2 -> 1.0: 16 breaking changes, all intended (required bump major): the EM groups moved from OME into
  Instrument and Image, ObjectiveSettings.Medium/RefractiveIndex removed (they are ImmersionLiquid's), the
  UUID fields strings with a pattern, and ElectronSource.ID required (an identifier, as all LiMi hardware
  IDs).
- 1.0 -> 1.1: 162 changes, all compatible (required bump minor): 158 optional fields and 2 entities added
  (QuantityRange, ElectronAperture), the immersion enumeration widened by "Oil", and the description
  (model 1.1.0, the model's URL in this repository).
- 1.1 -> 2.0: 16 breaking changes, all intended (required bump major; user, 2026-10-09: earlier versions of
  the extension need not stay compatible): StagePosition, StageTilt, StageBias and MultiStage removed, and
  Position, Tilt, Rotation, Bias, RawPosition and MultiStage from MechanicalStage and PiezoElectricStage.
  StagePosition served Position and RawPosition both, so Position.Rot and Position.Tilt repeated the stage's
  Rotation and Tilt, and the EM vendors' stage position was on the hardware while Leica, SVS and DICOM put
  theirs on LiMi's Plane. Now every stage position is Plane.PositionX/Y/Z, the other axes the extension's
  Plane fields in Plane's style (PositionM, Tilt = the primary or alpha tilt, TiltBeta, Rotation, each with
  a unit enum; RawStage, the same fields for ZEISS Atlas's RawStage), and the bias and multi-stage sample
  SamplePositioningSettings' (Bias, BiasType, BiasMode, SampleHeight, SampleRadius). 18 optional fields
  and RawStage added, compatibly. With it (user, 2026-10-09), the detector extension's per-image fields
  (Gain, Offset, Brightness, Contrast, ExposureTime, Binning, Enabled, Inserted; 85 fields over the detector
  subtypes) and ScanSettings.Detector removed: LiMi's Detector says "variable values modified during the
  Acquisition go in DetectorSettings"; Brightness and Contrast are DetectorSettingsExtension's, as are the
  analytical values of an acquisition (LiveTime, RealTime, PulseProcessTime, Input/OutputCountRate, Dispersion,
  OffsetEnergy, BeginEnergy, ElectronicsNoise, which differs between acquisitions, and CollectionAngleRange); a
  detector keeps where it sits (CollectionAngle, ElevationAngle, AzimuthAngle, the same in both TALOS files).
  Scans (user, 2026-10-09): ScanSettings, an abstract class every scan shares, is the parent of LiMi's
  ConfocalScannerSettings (re-parented), BeamScanSettings (EM, was Image.ScanSettings) and SlideScanSettings
  (Aperio's stripes); ConfocalScannerSettings' Rotation(+Unit) and ScanDirectionality moved up, and its
  IntegrationNumber/Unit/Method reshaped into ScanSettings.Integration[] {Number, Unit, Method} (Leica writes line
  and frame averages and accumulations at once), each marked moved_from (tests/test_linkml_converter.py follows
  them); FrameTime, LineTime added. Rules name an Integration item by its fields (Integration[Unit=Line,
  Method=Average].Number). Not mapped: the MICA's confocal-block times (its image is a widefield camera image),
  Phenom's `integrations` (line or frame unstated).

### Validation of the exports

All 14 export/ datasets validate with metaseed 0.54.0 against `imaging` 1.0, in full (2026-09-29): Delmic 12,
EMSIS 35, SVS 32, platy 32, DICOM 30, Zeiss 31, Cikteq Automap 40, Cikteq Normal 40, Phenom 54, ome-tiff 57,
Leica 29, Leica tilescan 97, TALOS 56, TALOS 2 56 errors - all "Field 'X' is required", no type, format,
constraint or unknown-field error. They are LiMi's own tier-1 requirements the sources do not state
(identifiers, names, pixel dimensions, objective and detector specifications, the Image's references to
Instrument, Experiment, Sample, AcquisitionSoftware). tests/test_metaseed_validation.py runs this (~15 s,
skipped without metaseed): metaseed's API against a temporary copy of the profile
(LOCALAPPDATA/XDG_DATA_HOME pointed at it), failing on any error but a missing required field. SVS's one
Property without a Name is its source key "", kept as it is.

The Hub validates the same way: a Delmic test dataset gave the same 12 issues there (deleted again, soft; the
user chose local validation only). Hub datasets need metaseed's tree serialization, not the nested export
(save_dataset silently stored an empty dataset): `MetaseedClient(...)._facade.load_nested(document)` then
`serialize(format='tree')`.

### metaseed workarounds (reported upstream, 2026-09-28; fixed on metaseed main, 2026-10-01)

Both reported to https://github.com/sorenwacker/metaseed/issues by the user, both fixed on metaseed's main
branch after its v0.55.2 release (biomero-converter-env runs main, 109f750d, 0.55.3.dev25).
- Slow validation (#311, fixed by #314): metaseed made a new SpecLoader, with an empty `_profile_cache`, for
  every nested entity and re-parsed the 1.2 MB profile each time (hours for TALOS). It now shares one parse
  per process: the export validation takes 25-45 s without the test's cache patch, which is gone.
- A `uri` field with a pattern failed on every value (#312, fixed by #313). The generator still writes such
  fields (the UUIDs) as strings with the pattern: metaseed validates them as uri now (checked on the
  ome-tiff export), but compare_specs rates string -> uri as breaking for OME.UUID, OMEBinaryOnly.UUID and
  TiffDataUUID.Value against the published 1.1.

### Generated metaseed profile

metaseed has no inheritance and no "one of": a slot over an abstract class is one field per concrete
subtype (Instrument.Laser, Instrument.Arc, ...), none required, so "an instrument has a light source" is
not enforced there. metaseed keys an entity by its `is_identifier` field, else by its first field that is
no reference; where that field is optional free text, an optional ID identifier is added (MapEntry,
BinData, Rights, ...), unless it is required in the model and optional only through its tier
(StageLabel.Name): then it is declared the identifier, so the entity keeps its key. Entities are written in
metaseed's containment order (each after every entity nesting it).

### LiMi XSD slips (worked around in the converter, original names kept)

- OpticalAperture uses `LensID` as its ID type; FilterCubeRef extends FilterCubeRef with a generic LSID;
  StageInsertRef/LightSensorRef name their ID attribute StageInsertID/LightSensorID.
- BeamSplitter has both an attribute and an element `TransmittanceProfileFile` (element slot ->
  `TransmittanceProfileFileElement`); MaskingPlate has an attribute named `ApertureNr.` (slot `ApertureNr`,
  `xsd_name` annotation) - a dot would split the slot's path.
- Typo `lluminationPowerSettingsUnit` (LightSourceSettings) kept; 7 unit slots have no value slot of their
  name (ReadNoiseUnit, XYZResolutionUnit, WavelengthUnit, MinTemperatureUnit, DevianceAngleUnit,
  ObservedIlluminationPowerAtBackObjectiveUnit, lluminationPowerSettingsUnit).
- LightSensor is referenced (LightSensorRef) but no element contains it: the only class the generated
  profile cannot reach; its references stay plain strings.
- LightPath has no Tier in the XSD; Tier 1 taken from reference/fullSchema.json (hand edit, `Tier_source`).

### Dates and IDs are taken gracefully (user, 2026-09-28)

- Image.AcquisitionDate is a datetime (OME's xsd:dateTime; LiMi's xsd:date kept as `xsd_range`). ISO 8601
  variations are taken as they come, without conversion (T or space, with or without a zone, `Z`); a value
  that is no datetime stays a Property. Other formats could be converted by a rule, as combinations.json
  does. metaseed accepts "2025-05-28 10:54:00".
- IDs and references accept any string: the 29 LSID-based ID types keep the XSD's pattern as an advisory
  `xsd_pattern` annotation only, so vendor IDs (`SS1735`, `9953543`) fit Instrument.ID. The UUID type keeps
  its pattern (a file link, no object ID).

### Values that stay Properties by design

- TALOS: AcquisitionDatetime and AcquisitionStartDatetime are Unix timestamps; combinations.json converts them
  (format "unix", seconds since 1970, UTC) into Image.AcquisitionDate, AcquisitionDatetime first. A "0" is an
  unset time, not converted, so TALOS's date comes from AcquisitionStartDatetime (2023-05-12T20:10:16+00:00,
  2022-03-09T17:43:42+00:00); the "0" stays a Property, the converted timestamp goes (the date holds it).
- ome-tiff: OME's ObjectiveSettings Medium "Oil" fits no LiMi ImmersionLiquidType (Mineral Oil, Silicone
  Oil, ...), and is not guessed. The objective's own ImmersionType takes "Oil" since 2026-09-30: OME's value,
  added to ImmersionTypeList, not a guess at the kind of oil.
- Where a source states a value twice (ome-tiff's Huygens annotation and its own OME fields: pixel sizes,
  wavelengths, immersion refractive index), the second copy meets a filled field and stays a Property; a
  test checks the two agree. `RefrIndexMedium` is per channel: channel 0's value goes to
  MountingMedium.RefractiveIndex, channel 1's collides and stays in its channel item.

### Leica confocal channels (checked 2026-10-01)

A LAS X sequential scan's image channel k is sequence k (HardwareSetting.LDM_Block_Sequential.
LDM_Block_Sequential_List, which biomero-converter's LeicaSource drops), whose active detector n has the
spectral band n (ConfocalSettingDefinition.Spectro.MultiBand, numbered by detector Channel, given once,
not per sequence) and whose laser lines are the excitation. TileScan.lof (also MultiChannel.lif): sequences
HyD-SMD 4 (488 nm), Hyd-SMD 5 (561 nm), PMT 1 (405 + 488 nm); bands 1 Cerulean, 4 ALEXA 488, 5 mCherry; so
channels ALEXA 488, mCherry, Cerulean, matching their LUTs Green, Red, Blue. Checked on the pixels: channels
0 and 1 have HyD's background (half the pixels exactly 0, background std 0), channel 2 a PMT's (no zeros,
median 5, background std 1.1), so channel 2 is PMT 1. liffile 2026.7.14's coords['C'] (Cerulean, ALEXA 488,
mCherry) takes the main bands in band order whenever their count equals the channels', so all three of
these labels were wrong in biomero-converter's OME-Zarr/OME-TIFF until its LeicaSource joined them itself
(2026-10-01); not reported to liffile. The other
sequential files (3Channels_Small, ZStack_Small) run their sequences in ascending detector order, where both
orders agree. Band 5's dye is mCherry in the current setting, dTomato in the sequential master.

### Instrument serial numbers

A serial number goes to Instrument.CatalogNumber, LiMi's "Catalog, Part or Serial Number" (LiMi has no
SerialNumber): DICOM DeviceSerialNumber, Leica SystemSerialNumber, and Phenom's instrument.uniqueID
(MVE084613-20046-F; it was Instrument.ID until 2026-10-01, user). Fibics ATLAS states no microscope
manufacturer, model or serial at all, so none is mapped.

### DICOM example holds dummy patient details

`examples/dicom.json` has patient fields (PatientName, PatientID, PatientBirthDate, InstitutionName,
...), which reach `output/` and, as Property records, `export/`. They are dummy values, not real
identifiers (user, 2026-09-25), so they can be committed and shared. `dicom_ct_axial.json` and
`dicom_ct_reformat.json` (2026-10-01, from C:/Project/slides/dicom/2_skull_ct, GE CT) are de-identified at
the source: PatientIdentityRemoved YES, NAME^NONE / NOID, device SN000000, dates modified, UIDs remapped.

DICOM's Z size (user, 2026-10-01): SpacingBetweenSlices, then SliceThickness, as combinations in that
order (a rule would follow the source's own order, thickness first), each a positive number only. In
2_skull_ct the spacing equals the step between the slice positions (5.0, 2.5); the reformats state none
and their thickness is the step (2.0); a scout's spacing is -10 (one image, no stack). A Philips MR
(MRBRAIN.DCM) states 6 mm slices 7.5 mm apart, where only the spacing is the Z size.

### Environment

The package needs only linkml-runtime; `.venv` (uv) has that and pytest, so the linkml and metaseed tests
skip there, as in the docs CI. biomero-converter-env (conda) has linkml 1.11.1 and metaseed from its main branch (109f750d, 0.55.3.dev25,
for #313/#314) and runs every test. chardet kept at 5.2.0 there (linkml's ShEx generator pyshexc wants >=7.4.1 but is unused;
requests warns on 7.x). The metaseed CLI writes to `%LOCALAPPDATA%/metaseed`, whatever `HOME` is set to:
point `LOCALAPPDATA` and `APPDATA` at a scratch folder when trying profiles locally.

`.gitattributes` keeps `examples/*.json` byte for byte (`-text`): export/ records each file's SHA-256, and
with `core.autocrlf` Windows checked six of them out with CRLF, so the committed checksums differed from CI's
(Linux, LF) and the export freshness test failed there (2026-09-29).

## In progress

## Spatial metadata

Shared by every reader (2.1.0, 2026-11-26): readers turn their file into a metadata dict; `spatial_metadata`
returns the pixel size and position (µm) and the image's and stage's rotation (degrees) from the mapped
metadata, read from: rotation Image.BeamScanSettings / SlideScanSettings.Rotation; stage rotation Plane.Rotation /
Plane.RawStage.Rotation; position Plane.Position* (or Image.Pixels.Plane) / Image.StageLabel; pixel size
(Image.)Pixels.PhysicalSize*, else the field of view over the pixels (one axis: square pixels). A value without
a unit is in µm or degrees; a vendor whose unit differs states it in its rule (FEI: m, rad). Unit factors are
exact numbers in text (fractions); the angle reference is the degree. A vendor whose values are missing needs a
rule, not code in a reader. Checked against biomero-converter on its TIFF set (C:/Project/slides/tiff): the same
pixel sizes and positions, plus rotations.

Positions are in the image's frame (y down), so tiles place next to each other: a stage axis pointing the other
way is inverted by its rule's `factor` (-1), Fibics' stage y (user's choice, 2026-11-27, over a model field for
the axis direction or a flip in each reader). Checked on tile grids (C:/Project/slides/Benchmark Data: Supra,
Talos; UMCG_mito): a Fibics row step matches its ScanRot once y is inverted; Talos (FEI Titan
StageSettings.StagePosition, metres) gave no position before its rule. Talos tiles' content is turned 90 degrees
against their stage steps, which its header does not state: -Y and a `constant` combination of 90 degrees
(written only where no rotation is stated), a rotation rather than exchanging x and y (user, 2026-11-27).
Ciqtek (Stage.StagePosY): -Y (2026-11-27), checked on a row of SEM4000X Automap tiles (C:/Project/slides/Ciqtek/
Automap): with -Y each tile joins its neighbour on the right (overlap correlation ~0.70, under 1 um off), without it
they did not overlap. The row steps diagonally, so a rotation of +135 instead of -Y fits it equally; -Y was chosen as
for the other FEI-format stages. Helios and Phenom have no tile grid to check against yet.
Ciqtek from software 3.2.9 (2026-12-10, user's choice to go by version for now): -X, -Y and ElectricRotate inverted,
by a rule's `factor_since`. A 21x21 STEM-BF grid (C:/Project/slides/STEM-BF, 3.2.9.417, ElectricRotate 27) is
mirrored with -Y alone: each next row overlaps a tile's bottom edge, each next column its left edge, which only -X
with -Y (or neither) explains, and the user's viewer needed the rotation inverted too. The same rule puts the
Automap row (3.2.3.300) 180 degrees off (its next column overlaps the right edge), so before 3.2.9 it stays -Y with
the rotation as written. No header field besides the version (and the rotations) differs; versions between 3.2.3
and 3.2.9 are unseen and taken as the older. A snake recording order does not matter: positions and overlaps are
compared per pair of tiles.
Overview: docs/positioning.md.

## The model and the pipeline

See docs/model.md and docs/maintaining.md for the full account.
- Model: `src/imaging_metadata_converter/models/imaging.yaml` (LinkML, style of the OME LinkML schema
  https://github.com/gouttegd/yamf-playground/blob/main/linkml/ome/ome.yaml, LiMi's PascalCase names),
  importing `imaging_units.yaml` (units enums, with aliases: LiMi's unit names and an ASCII form such as
  "um"), `imaging_provenance.yaml` (Property, SourceFile, SourceMapping) and `imaging_extension.yaml` (what
  the source files hold beyond LiMi, mostly EM; mixins OMEExtension, InstrumentExtension, ... used by the
  model's classes; shared Quantity {Value, Unit}, QuantityRange, Vector2D). Edited by hand; version 2.0.0.
- Created once from the whole LiMi XSD by `python scripts/linkml_converter.py` (refuses to overwrite
  without --force). Rules: extension base -> `is_a`; an abstract `*Group` -> a slot over its (abstract)
  type with a type designator; `*Ref` -> a reference slot without `Ref` (`inlined: false`); Settings' ID
  refers to the component; the XSD's `Split` -> a `Role` field on LightSource, limited per class;
  descriptions the XSD lacks from OME 2016-06 ome.xsd (`reference/ome-2016-06.xsd`, CC BY 3.0, attributed)
  or derived, each with `description_source`. The script stays for comparing a future LiMi XSD; a test
  checks everything it yields is still in the model.
- Hand edits: the three imports and their mixins/CustomProperties/SourceFile slots; OME.ID/Name (metaseed
  datasets identify their root); LightPath Tier; MaskingPlate.ApertureNr; Image.AcquisitionDate as datetime;
  ID patterns advisory; `default_subtype` annotations on abstract classes (LiMi's Generic* subtypes;
  Stage -> MechanicalStage and Software -> AcquisitionSoftware chosen by the user) - where values for an
  abstract class go; exact_mappings/close_mappings with prefix ome: to the OME LinkML schema (21 classes, 55
  fields; a name match with another meaning is only close).
- EM groups follow LiMi's hardware/settings split: ElectronSource under Instrument; ElectronBeamSettings
  (referring to its ElectronSource), ElectronOpticsSettings and ScanSettings under Image; the operator is
  Experimenter.UserName, the start of acquisition Image.AcquisitionDate. Immersion medium and refractive
  index go to ObjectiveSettings.ImmersionLiquid, as in LiMi.
- Model paths (ModelPaths): start at a class with an identifier (OME, Image, Pixels, Laser, ...) and run
  through components without one: `Image.ElectronBeamSettings.WorkingDistance.Value`,
  `Plane.RawStage.PositionX`, `Pixels.PhysicalSizeX`. mappings.json targets are these paths (tested);
  a target may hold `[*]`, the index of the list item the value comes from
  (`Pixels.Channel[*].Fluorophore.ExcitationWavelength`). The mapper's name matching indexes the paths, plus
  aliases for abstract classes (`Detector.Name` -> `GenericDetector.Name`). A vendor wrapper
  (`FEI_TITAN.FeiImage`, `FibicsXML.Fibics`) or the root of an OME document is left out of the paths the
  rules see.
- metaseed profile: `python scripts/metaseed_generator.py` -> `profile/imaging.metaseed.yaml` (profile
  `imaging` 2.1, 230 entities, 3728 fields), inherited fields written out, references as ID strings,
  constraints from enums, patterns and bounds, LiMi tiers as metaseed tiers. The exporter
  (`scripts/dataset_exporter.py` -> `export/`) places a record by name only at a class a model path starts
  at (or an abstract class, into its default subtype), never at a component; a unit alias is stored as the
  unit, with `SourceMapping.SourceValue` keeping the source's spelling.
- Kept as references, read only by the XSD conversion and its tests: reference/LiMi_XMLSchema.xsd,
  reference/ome-2016-06.xsd, reference/fullSchema.json (a test checks every property is in the model),
  reference/LiMi_Model.json.
- Retired (in the consolidator's git history): mappings/schema.json, schema.extended.json, ProfileConverter,
  the `consolidate` command (Consolidator) and the image readers (TiffSource, ImageSource, ome_tiff_util).

## How new, unmapped metadata is kept

Nothing a source holds is dropped; unmapped metadata stays reachable at its source path.

In `output/` (`scripts/convert_examples.py`), for example with a source
`{Make: Acme, NewVendorKey: 42, Beam: {WD: 0.005, NewBeamSetting: 'on'}, Odd: {Deep: {Value: 1.5}},
ACME_TAG: {Model: X1-rev2, Serial: S123}}`:
- `NewVendorKey` (no rule, no model name match) stays at `NewVendorKey`.
- `Beam.NewBeamSetting` lands at `Image.ElectronBeamSettings.NewBeamSetting`: a subtree rule (`Beam.*` ->
  `Image.ElectronBeamSettings`) carries new fields of that group along.
- `Odd.Deep.Value` (unknown group) stays as it is.
- `ACME_TAG` is a vendor wrapper: its unmapped `Serial` stays at `ACME_TAG.Serial`; its `Model` has a
  rule and goes to `Instrument.Model`, as if the wrapper were absent (had a top-level `Model` taken
  `Instrument.Model` first, it would stay at `ACME_TAG.Model` instead of overwriting).
- Every leaf gets a SourceMap entry (output path -> source path), e.g.
  `Image.ElectronBeamSettings.NewBeamSetting: Beam.NewBeamSetting`.

In `export/` (metaseed dataset, `scripts/dataset_exporter.py`): metaseed rejects undeclared keys, so each
such value is a `Property` record under `CustomProperties` of the nearest anchor (Image, Instrument, else
OME): `Name` = source path, `Value` = JSON-encoded value, `SchemaPath` = where a rule moved it. A record that
fits no declared field (a vendor object where the model has a string) is taken apart into one Property per
leaf. Values that fit a declared field are typed, with a `SourceMapping` record (e.g. `Make` ->
`Instrument[0].Manufacturer`). Record IDs follow OME's `Type:N` convention (`Property:2653`,
`SourceMapping:12`, `SourceFile:0`); what a record is about is in `Name`/`SchemaPath`/`Field` - IDs made
of paths were considered and not taken (user, 2026-09-28).

What follows from a new example or new metadata:
- The output/ and export/ freshness tests (tests/test_examples.py, tests/test_dataset_exporter.py) fail
  until `scripts/convert_examples.py` and `scripts/dataset_exporter.py` are rerun; the no-data-loss tests
  (tests/test_no_data_loss.py) confirm every new value is kept, and tests/test_metaseed_validation.py that
  the exports validate.
- `AcquisitionMetadataMapper.unmatched_fields()` lists output paths the model does not have - the
  candidates for new rules.
- To make a value typed: add a rule to mappings.json (its target a model path - a test checks it is in
  the model; add the field to imaging_extension.yaml if missing). A change to the model makes the
  committed profile out of date (a test fails until `python scripts/metaseed_generator.py` is rerun); then
  rerun both example scripts, and the value moves from a Property to a typed field. To publish the changed
  profile, see "Hub state".

## How new model fields are decided

The criteria the extension (imaging_extension.yaml) grew by, 2026-09-30, while raising the examples'
coverage (user: "match values from source formats to the extended model, extending the model following its
structure, for common fields in the source data"). A value is only a candidate if the analytics
(scripts/model_fit.py) list it as not covered; each step is tried in order, and the first that applies wins.

1. A rule to a field the model has, before any new field. The model is LiMi (itself OME 2016-06) plus the
   extension; a vendor name that means an existing field gets a rule, whatever it is called: DICOM
   ManufacturerModelName -> Instrument.Model, Leica ObjectiveNumber -> Objective.CatalogNumber, TALOS
   LastMeasuredScreenCurrent -> ElectronBeamSettings.Current. A value that already reaches its field by the
   mapper's automatic match needs no rule (the analytics list those to check: DICOM Rows matched Plate.Rows
   automatically, so a rule sends it to Pixels.SizeY). A mapper feature comes before a model field when only
   the source's form is in the way (a list item, PixelSpacing[0]; a spaced string, BDV "1100 1100 1150"; a
   renamed field in a collapsed record, Detectors.*.DetectorName; a unit left unstated).
2. Only acquisition metadata: what the instrument is (hardware: Instrument and its components) or how it was
   set for this image (settings: Image and its settings classes). Not processing history (Velox's
   Operations/Features), file bookkeeping (Core.MetadataSchemaVersion, GUIDs), UI or software state (LIF
   triggers, autofocus, filter-wheel positions), or patient and administrative data (DICOM). Those stay
   Properties, kept and traced.
3. Common to the data: a new field is added when more than one source (vendor or file) states it, or when it
   is a core parameter of its modality that LiMi has no place for (the EM detector's collection angles, live
   and real time, spectrum energies). A value only one vendor writes, and specific to that vendor's design,
   stays a Property: TALOS's lens intensities, probe and illumination modes, EFTEM and mains lock were left
   out, while its C1/C2 intensities became Condenser1/2 because Cikteq writes Condenser/Condenser2 too, and
   LineInterlacing was added because TALOS and Phenom both write it.
4. Clear meaning: the source's meaning has to be certain enough to state in the field's description. Where
   it is not, the value stays a Property rather than a guess: LIF's spectral bands as the image's channels
   (band i = channel i is wrong: see "Leica confocal channels"), ScanSpeed (LiMi's ScanningFrequency is a percentage), a white-light
   laser's wavelength 0 is placed only because the file says 0. Values that would need translating (Argon
   -> laser type Gas, TL-BF -> Brightfield) are not translated.
5. The model's structure, not the vendor's:
   - on the class that owns the concept, following LiMi's split of hardware and settings (as Objective and
     ObjectiveSettings): an aperture's diameter and position as set for the image are ElectronOpticsSettings.
     Aperture, a detector's fixed values are the detector's (one per detector, not a Configuration record),
     how it was set for the image the DetectorSettings of the channel's LightPath, naming it by ID;
   - a detector is the subtype a source states (Leica's PMT, HyD), else a GenericDetector: a camera's
     sensor (CCD, CMOS) is not guessed from its product name;
   - on LiMi's classes through the extension's mixins (InstrumentExtension, DetectorExtension, ...), new
     groups as classes of their own (ElectronAperture);
   - the instrument as a whole (Instrument.Manufacturer, Model, CatalogNumber, Type: the extension's) apart from
     its components: a light microscope's body is LiMi's MicroscopeStand, inverted or upright as the source
     states (Leica's MicroscopeModel, IsInverseMicroscopeModel), its system the Instrument's Model (Leica's
     SystemTypeName, Cikteq's ProductName); Instrument.Name is a name a user gave it (DICOM's StationName), and
     Type the kind of instrument (DICOM's modality), not a product family (Velox's InstrumentClass, Phenom's
     type, which stay Properties); user, 2026-10-09;
   - EXIF's Make and Model are the recording equipment: the instrument, or the camera where camera software wrote
     the file (its own OlympusSIS block: EMSIS's Xarosa); user, 2026-10-09;
   - what several kinds of a thing share defined once, on a parent they have in common (ScanSettings for confocal,
     beam and slide scans), LiMi's own fields moved up to it where they are not confocal's alone; a field of
     LiMi's is reshaped only where its shape cannot hold what sources state (Integration, a list), and marked
     moved_from;
   - LiMi's names and terms first, then OME's: Instrument.CatalogNumber, LiMi's "Catalog, Part or Serial
     Number", not a SerialNumber LiMi does not have; "Oil" from OME's immersion list, not a new term;
   - the shared classes for values with a unit or several parts: Quantity {Value, Unit} with the unit as
     free text, QuantityRange {Begin, End, Unit}, Vector2D {X, Y}; typed ranges (float, integer, boolean)
     wherever the values are numbers or flags. A field on one of LiMi's classes beside LiMi's own fields
     takes their style instead: Plane's PositionM and PositionMUnit, as its PositionX and PositionXUnit;
   - one place per meaning: what LiMi already holds for every source (the stage position, Plane.PositionX)
     is not repeated elsewhere for some (MechanicalStage.Position); tests/test_redundancy.py checks for a
     field repeating one above it, and for a source name sent to different fields by different rules.
6. Additive by default: new optional fields, classes and enumeration values, so the profile stays compatible
   with the published version. A removal is for consistency only (ElectronOpticsSettings.Apertures, text beside the
   Aperture records, and Detector.Configuration, ActiveConfiguration, which no example filled, went in 2.0): a
   field repeating another, or placed against LiMi's structure, goes with the change that frees it, and the
   major version goes up (2.0: the stage off the hardware, see "Profile versions"; user, 2026-10-09).
   Earlier versions of the extension need not stay compatible.
7. A unit the source leaves out is stated only with reasonable confidence: the vendor's convention is known
   and the values agree with it and with each other (TALOS's SI units: 4 nm pixels x 2048 = the 8.19 um
   field of view, 2048 lines x 0.207 s = the frame time; Cikteq's working distance in mm; Aperio's slide
   position in mm, within a 75 x 25 mm slide). Cikteq's beam current and point time have no unit, as pA/nA and
   us/ns cannot be told apart. An implied unit qualifies numbers only.
8. Checked as a whole: a synthetic test for every new mapper or exporter code path before real data; then
   the profile, output/ and export/ regenerated, the no-data-loss and metaseed validation tests passing, and
   the analytics showing the keys moving to covered with Kept and Traced still at 100%. Before a rule for a
   shared or short key, every example holding that key is checked, not only the ones where it is placed
   (Cikteq's "2min52s" under TALOS's Scan.FrameTime rule showed why).

## TODO

- [ ] Light-source role (user, 2026-09-28), done but for LEDs: a Leica laser exciting a channel with a dye
      has Role Fluorescence, an LMD laser Microdissection, and a Leica widefield channel's open TL shutter
      names a transmitted lamp, a FLUO channel's open IL shutter an incident one (GenericExcitationSource,
      Role Transmitted / Fluorescence; 2026-10-01). The MICA's LEDs (ILLEDWavelength0-3: 365, 470, 555,
      625 nm) are on in no channel of any file at hand, so none is a light source yet.
- [ ] Map the SP5's AOTF intensities (lif_sp5_metadata `HardwareSettingList.FilterSetting.*AOTF*.Intensity`):
      a record's `Variant` is the transmission in %, its `Data` the laser line it is for (`Visible
      AOTF-7.Intensity[4]`: Data 514, Variant 14.997, also in its Description "AOTF (514)"), so a rule needs
      both. On the HyD and PMT records `Data` is the detector's number. These `Data` keys are in scope
      again since the out_of_scope.json review (2026-10-09); on the other devices `Data` is always 0.
- [ ] Unit for Cikteq's beam current, once known (Beam.RealAbsCurrent: -67 to +11, sign unexplained; pA and
      nA cannot be told apart). Its point time is in us (2026-10-01): in all 13 Cikteq files the frame time
      over the pixels (and line/frame adds) is 1.19-1.21 x PointTime in us (3.0 -> 3.58-3.62 us, 5.0 -> 5.92
      us), the rest being line overhead; in ns or ms it would be off a thousandfold.

### Gaps in the EM ontologies, seen from the model (2026-12-17)

A draft list (outside this repository) of what FBbi and EDAM-Bioimaging, the ontologies the BioImage Archive uses,
lack for volume EM and correlative light and electron microscopy (CLEM): imaging methods, sample preparation,
labels, analysis steps and acquisition parameters. Most of it is for the ontologies alone; this model was checked
for the parts it holds: acquisition values, and the lists people fill in. A new field still needs a source that
states it ("How new model fields are decided", 3); where none does, the user chose to wait for one. Vendors'
detector names are kept as they are, not translated into signal terms (user).

Done in model 2.1.0 (no ontology changed, user):
- EM values for five lists people fill in: imaging methods (ImagingMethodList, the range of
  Channel.IlluminationType, recorded per channel as LiMi and OME record it: SEM, TEM, STEM, STEM-in-SEM, multibeam
  SEM, electron tomography, cryo-ET, EDS, EELS, and the volume-EM methods SBF-SEM, FIB-SEM, array tomography, ssTEM,
  ssET), EM stains (HystochemistryType), resins and vitreous ice (MountingMediumType), CLEM, ultrastructure and
  connectomics (ExperimentPurpose), grids, tape, wafers, ITO glass and SEM stubs (SampleHolderType).
- ElectronBeamSettings.LandingEnergy, from TFS xT's EBeamDeceleration (Aquilos example).
- Image.IonBeamSettings (Aperture, AccelerationVoltage, Current), for the ion beam of a FIB-SEM, from Fibics Atlas
  3D's ATLAS3D.Slice.FIBAperture ("30kV:700pA", kept whole as the Aperture, split by pattern combinations for kV and
  pA or nA).
- The SEM's aperture: Fibics Image.Aperture ("1.5 kV | 1.5 nA [An]", a Zeiss aperture named after the voltage and
  current it gives, split the same way) and xT's EBeam.Aperture ("AVA", with its ApertureDiameter), both as
  ElectronOpticsSettings.Aperture[0] (a literal index, which without_selectors strips for the tests). A Preset
  field was tried and dropped (user): Fibics' strings are apertures, and the Phenom's spotPresetName ("Image")
  alone would not make a field.
- xT's Scan.Integrate as Integration[Unit=Frame,Method=Sum] (the user: several frames captured, then summed or
  averaged); Scan.Average stays a Property (user): xT writes 0 for no averaging, and Integration.Number is at
  least 1. Research (2026-12-18): Integrate 0 and 1 both mean a single frame, and many files write 0 (Scios,
  Helios G4 PFIB CXe), which Integration.Number (at least 1) would reject: [ ] map only 2 or more, or write 0 as 1.
  Drift-corrected frame integration is not always in the INI: the xT XML's BinaryResult FilterType and
  FilterFrameCount (32 where the INI says 0) state it. [Image] Integrate can differ from [Scan] Integrate (Quanta
  5 against 1).
- xT's Beam.Spot (Aquilos 7, PFIB -7) as ElectronBeamSettings.SpotSize, as the Phenom's spotSize: xT's spot number,
  a beam-current preset at the voltage chosen (the current itself is EBeam.BeamCurrent). Research (2026-12-18):
  Spot is an index of current presets, each step doubling the current, from a zero point the column sets: Nicole
  columns (Apreo, Aquilos, Scios) 7 = 50 pA, 12 = 1.6 nA; Elstar (Helios) 1 = 1.6 nA, -5 = 25 pA, -7 = 6.25 pA. So
  -7 is a low current on a Helios, not a sign error; it is no size, and not comparable between columns. The
  physical spot size is the xT XML's SpotSize (tag 34683, in m).
- xT's System.Software ("14.5.1.432") stays a Property (Instrument.Software), and its numeric part gives
  AcquisitionSoftware.Version by a pattern combination: a rule would send the name Software to two fields (TIFF's
  Software tag goes to .Name), which tests/test_redundancy.py rejects; a combination is no rule.
  AcquisitionSoftware.Name is "xT" wherever System.Software is there (a constant combination: the user's default
  name for software a format implies, only where the source names none).

Done in model 2.2.0 (user, 2026-12-18), on eight more examples (the xT ones of the research, a Zeiss Ultra 55 and a
Gatan 3View DM4; RosettaSciIO's Zeiss Merlin left out, GPL-3.0) and the user's Zeiss Gemini (a Sigma 300):
- IonBeamSettings.IonSpecies from xT's IBeam.Source; IBeam.HV, BeamCurrent, Aperture and IScan's line time,
  integration and interlacing as EBeam's and EScan's. Rules gained target_by (user: [Beam] is the beam its Beam.Beam
  names, generically): Beam.* and Beam.Spot by Beam.Beam, the xT XML's Optics.*, Optics.AccelerationVoltage, the
  apertures and Acquisition.BeamType by Acquisition.BeamType. A rule set aside by target_by takes its unit along.
  The ion aperture stays IonBeamSettings.Aperture (user); test_redundancy has PARALLELS (IonBeamSettings as
  ElectronBeamSettings' counterpart) and 'source', 'aperture' reviewed.
- xT's Spot to ElectronBeamSettings.SpotIndex (user), SpotSize and SpotIndex described.
- Rules gained minimum (user): xT's Integrate 0 stays where xT wrote it.
- The xT XML's single aperture fills ElectronOpticsSettings.Aperture[0] with the INI's (user), so one aperture is one
  item; the "[]" rule is set aside for xT (Core.ApplicationSoftware), the Talos keeps its list.
- Plane.SliceDepth and NominalSliceDepth from Fibics' ZPos and NominalZPos (um); Gatan's SBFSEM.Record.Slice thickness
  (nm) to Pixels.PhysicalSizeZ.
- Vacuum.ChargeCompensation from ZEISS's CC keys; ZEISS's vacuum mode and chamber, system and gun vacuum.
- ZEISS SmartSEM's core values, from its [label, value, unit] lists (index rules; the mapper counts them when it looks
  for a wrapper): voltage, probe current, working distance, stigmation, beam shift, aperture size and number, image
  pixel size, field of view, scan rotation, dwell and line time, the four integration counts, the stage as RawStage
  (its own readout: no axis orientation claimed), detector, brightness, contrast, user name, the date, the version's
  numeric part and SmartSEM as the default software name. Angles state deg: ZEISS writes the unit as a degree sign.
- ZEISS's Cycle Time as FrameTime (user, 2026-12-18): one frame's time, its lines times the line time in both
  examples; Secs and Mins are now spellings of s and min. ZEISS's Mag and Gatan's Indicated Magnification as
  Objective.Magnification, as the Talos's STEM magnification.
- Model 2.3.0 (user, 2026-12-18): ElectronBeamSettings.FilamentCurrent from ZEISS's Fil I (measured; Fil I Target
  stays). ZEISS's Ext I Monitor as EmissionCurrent: the current a Schottky emitter gives to its extractor, as
  xT's EmissionCurrent (96-222 uA in its examples, ZEISS's 150.4 and 84.5 uA).
- Gatan DM's core values: the pixel size from ImageData.Calibrations.Dimension[0] and [1] (an index rule on a list of
  records, new), size, voltage, working distance, probe current, aperture size, field of view, dwell (DigiScan's
  Sample Time, us), rotation, detector, and the date from DataBar's Acquisition Time (OS), a Windows FILETIME (written
  as a float, now read) rather than its Acquisition Date in the PC's regional format.

Open:
- [x] Which ion a FIB uses (done in 2.2.0, above) (gallium, xenon, argon, ...): the TFS PFIB and Aquilos examples are SEM images,
      without an IBeam section. Research (2026-12-18): xT's [IBeam] Source names the plasma gas (Source=Argon,
      ColumnType=Zeus, Helios G4 PFIB, xT 14.5.1.432, in DeMarcoLab/fibsem's fibsem/detection/test_image_2.tif at
      commit 1c8e8b6); AutoScript's IonBeam.Source.PlasmaGas agrees. No Ga FIB or Hydra header found. In that file
      [IBeam] ApertureDiameter (9.45e-08 m) equals the XML SpotSize, so it looks like a spot size, not an aperture;
      [IBeam] uses SI units (HV V, BeamCurrent A, lengths m); [Beam] Spot is empty in an ion image.
- [x] A slice's depth in a volume-EM stack, and the slice thickness (done in 2.2.0, above). Research (2026-12-17), two
      sources now state them:
      - Fibics Atlas 3D, ATLAS3D.Slice (EMPIAR-10819): ZIndex the slice number; NominalZPos the planned depth so
        far, in um (0.0152 + ZIndex x 0.005, the 5 nm planned thickness); ZPos the measured depth so far, in um
        (IsZMeasured true; the value in the file names), so each slice's real thickness varies. FIBLineSpacing 0,
        FIBLineNo 0, EndFIBLineNo -1: line-by-line milling, unused here, meaning unconfirmed. The planned thickness
        itself is only in the Atlas project file (Atlas3D.a3d-setup, Settings/Imaging/DefaultAcquisition/Interval/
        Distance/Interval; read by pystack3d's utils_metadata_fibics.py).
      - Gatan 3View DM4 (EMPIAR-10094, Zeiss SEM): SBFSEM.Record.Slice thickness 50.0 and CutStep 50.0, in nm (no
        unit in the tag; EMPIAR's "50 nm slices" and the dimension scale agree); Record.Slice number 1000 probably
        the planned count; Approach.* are the approach cuts. The slice index is only in the file name.
      - TFS Auto Slice & View (EMPIAR-11419, Helios G4 PFIB): no thickness, index or depth in the TIFF; Stage Z
        stays the same; the index is only in the file name.
      - Zeiss SmartSEM CZ_SEM: FIB slicing keys (ap_fib_slice_width, _height, _x, _y in nm, _angle, ap_fib_slice_index),
        all 0 on a Merlin without FIB; no cut-thickness key for serial block-face.
      The EMPIAR-10094 DM4 holds a depositor's email address (SBFSEM.E-mail Alert.Send to): remove it before using
      the file as an example.
- [x] Charge compensation (gas blown at the sample against charging; done in 2.2.0, above): Vacuum.VacuumMode and
      SampleVacuum cover low-vacuum mode. Research (2026-12-17): only Zeiss SmartSEM's TIFF header (CZ_SEM) records
      it, in RosettaSciIO's test file test_tiff_Zeiss_SEM_1k.tif (Merlin, SmartSEM V05.07, CC off): dp_cc_status
      'CC Status' False, dp_cc_type 'CC Type' 'Stand Alone', ap_cc_pressure 'CC Pressure' 0.0 %,
      dp_cc_on_gis_channel 'GIS Channel with CC' 'None'; beside them dp_vac_mode 'Vacuum Mode' 'High Vacuum',
      ap_hp_target 'VP Target' 10 Pa, dp_ep_mode 'EP Gas' 'Air', ap_chamber_pressure 'Chamber' Pa, dp_fixed_aperture
      'VP Aperture', dp_vp_optibeam. Fibics XML (Microscope.SystemVacuum, StageBias only), Gatan DM4 (chamber
      pressure in Torr only) and TFS xT ([Vacuum] ChPressure, Gas, UserMode; [System] ESEM) have none. Focal CC
      blows nitrogen just above the block face (Deerinck et al. 2018, PMC5910240); low vacuum is a separate means.
      No real file with CC on was found, so CC Type's value for focal mode is not known.
- [ ] How accurately a light image is registered onto an EM image (CLEM): no example. Research (2026-12-17): REMBI's
      "Image correlation" has three free-text fields (alignment method, fiducials used, transformation matrix,
      "filename if present"); the BioImage Archive stores them as strings (S-BIAD2993 pastes a 3x4 affine,
      S-BIAD4355 names a BigWarp landmarks file, for EM04468_2_8T, the HeLa sample of the Crossbeam example);
      EMPIAR has no such fields. No standard (REMBI, OME-XML, OME-Zarr 0.6) has a field for the registration's
      error; of the CLEM tools only 3DCT writes one ("rms error (in 2d pixels)"). OME-Zarr 0.6 (RFC-5) holds
      transforms between images in a scene (input, output, type: affine, displacements, ...).
      PlaneTransformationMatrix relates an image to the stage, not one image to another. A class for a
      registration between two images would need: source and target image, transform type, matrix (or a file for
      a non-linear one), method, fiducials, software, and an error with its unit and metric.
- [x] xT's EBeamDeceleration.LandingEnergy and StageBias are mapped whatever its ModeOn says (code review): right.
      Research (2026-12-18), nine headers: when on, LandingEnergy (eV) = HV - StageBias (V), ImmersionRatio =
      HV / LandingEnergy, [Beam] HV stays the gun voltage (Helios G4 UX, Zenodo 5215574: HV 550, LandingEnergy 350,
      StageBias 200); when off, every SEM image has StageBias 0 and LandingEnergy = HV, so not stale. The section
      always describes the electron beam: an ion image (fibsem test_image_2) has ModeOn Off, LandingEnergy 2000
      while its ion HV is 30000, which ElectronBeamSettings.LandingEnergy states correctly. [Beam] FineStageBias
      can be non-zero (-500, -1533.33) while off: not the stage bias, leave unmapped.
- [ ] xT's Beam section repeats the active beam's values (HV, Stigmator, BeamShift): now placed in the beam's own
      settings by Beam.Beam (2.2.0), still as Properties beside the mapped EBeam/IBeam ones.
- [ ] Cikteq and the Phenom state a software version but no name, and their programs' names are not known for
      certain, so they have no default name yet. Research (2026-12-17): CIQTEK gives its SEM software no product
      name ("the CIQTEK SEM Microscope software"; AutoMap, of the Cikteq example's name, is an optional module);
      System.Version 2.6 is probably the header's format version. The Phenom's application is most likely Phenom
      ProSuite (not stated for the Pharos); the example's PPI block (version 2.1.0_release) is the Phenom
      Programming Interface (PyPhenom), so that image was saved by a script.
- [ ] Found reviewing the beams across all examples (2026-12-18), older than this work: the Phenom's acceleration
      voltage is -5 kV (it writes the gun's sign); Cikteq's Beam.RealAbsCurrent is -64.38 with no unit, its
      Beam.BeamType a code ("1"); empty xT values (EmissionCurrent '') export as an empty object.
- [ ] Not read: HEU-MatCHMaker's Hitachi and JEOL examples keep their metadata in a .txt beside the image.
- [ ] ZEISS left unmapped: Beam Current (80 uA in both examples, a setting whose meaning on a field-emission gun
      is not known; user: leave it until it is), Serial No. ("Sigma 300-06-05", model and serial in one, as Fibics' Image.Machine). Gatan's chamber
      pressure is in Torr, and the Vacuum fields have no unit beside them, so it is left unmapped.
- Not mapped, meaning unclear (criteria 4): xT's Specimen.SpecimenCurrent (one vendor), Fibics Image.Machine
  ("Crossbeam 540-47-62": the model plus what may be a serial), Fibics BeamInfo items ("BeamI 1500.0 pA").
