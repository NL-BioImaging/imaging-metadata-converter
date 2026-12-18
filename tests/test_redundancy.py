"""One place per meaning, in the model and in the rules that map onto it.

MechanicalStage.Position.Rot once repeated MechanicalStage.Rotation (a class shared by Position and RawPosition
carried fields only one of them needed), and the EM vendors' StagePosX went to the stage hardware while Leica's
went to Plane.PositionX. These tests look for both kinds of repetition.
"""

import json
import os
import re
import tempfile
import unittest
from collections import defaultdict

from imaging_metadata_converter.AcquisitionMetadataMapper import DEFAULT_MAPPINGS_FILE, rule_targets, without_selectors
from imaging_metadata_converter.ModelPaths import ModelPaths

EXTENSION_SCHEMA = 'imaging_extension'

# components whose fields repeat their owner's by design: the stage's raw readout of the Plane's axes
MIRRORS = {'Plane.RawStage'}
# components that are another's counterpart, their fields named alike by design: the ion beam's settings and the
# electron beam's, as xT's IBeam section repeats its EBeam section's names
PARALLELS = {'Image.IonBeamSettings': 'Image.ElectronBeamSettings'}

# names every kind of record has, which mean something different in each
STRUCTURAL_NAMES = {'ID', 'Name', 'Type', 'Value', 'Unit', 'Begin', 'End', 'X', 'Y', 'Annotation'}

# source names too generic to mean the same wherever a source writes them
GENERIC_SOURCE_NAMES = {'id', 'name', 'type', 'width', 'height', 'left', 'top'}

# source names that do go to different fields, each reviewed (2026-12-18): xT's System.Source is the electron
# source's type ("FEG"), its IBeam.Source the ion species ("Argon"); an aperture is the electron optics' (a list,
# with its diameter) or the ion beam's (its name, IonBeamSettings.Aperture, user)
KNOWN_DIFFERING_SOURCE_NAMES = {'source', 'aperture'}


def same_name(name, other):
    """Whether two field names name the same thing: equal, or one the other cut short within a word (Rot,
    Rotation), not a compound of it (Begin, BeginEnergy)."""
    short, long = sorted((name, other), key=len)
    return name == other or (len(short) >= 3 and long.startswith(short) and long[len(short)].islower())


def defining_schema(paths, class_name, slot_name):
    for ancestor in paths.view.class_ancestors(class_name, mixins=True):
        if slot_name in (paths.view.get_class(ancestor).attributes or {}):
            return paths.view.in_schema(ancestor)
    return paths.view.in_schema(class_name)


def repeated_fields(paths, extension_schema=EXTENSION_SCHEMA, mirrors=frozenset()):
    """(field path, the field above it that it repeats) for each field of a component named as a field of a
    class above it, where the extension has a part in at least one of the two; LiMi's own names are not
    ours to change."""
    found = []

    def walk(class_name, path, ancestors):
        for slot_name, slot in paths.slots(class_name).items():
            child_path = f'{path}.{slot_name}'
            seen = [owner for owner, _, _ in ancestors] + [class_name]
            is_component = slot.range in paths.classes and bool(slot.inlined or slot.inlined_as_list) \
                and paths.is_component(slot.range) and slot.range not in seen
            if is_component and child_path not in mirrors:
                walk(slot.range, child_path, ancestors + [(class_name, path, slot_name)])
            for owner, owner_path, held_by in ancestors:
                for other in paths.slots(owner):
                    if other != held_by and slot_name not in STRUCTURAL_NAMES and same_name(slot_name, other) \
                            and extension_schema in (defining_schema(paths, class_name, slot_name),
                                                     defining_schema(paths, owner, other)):
                        found.append((child_path, f'{owner_path}.{other}'))

    for start in paths.tree():
        walk(start, start, [])
    return found


def target_field(target, mirrors=frozenset(), paths=None, parallels=None):
    """The field a rule's target is a part of: Plane.PositionXUnit and Plane.PositionX are one field, a
    Quantity's Value and Unit one, a list item's field the list's, a mirror's field its owner's, a parallel
    component's field its counterpart's, and a detector's settings written with it the settings'."""
    field = re.sub(r'\[\*?\]', '', without_selectors(target))
    field = paths.settings_path(field) if paths is not None else field
    for mirror in mirrors:
        field = field.replace(f'{mirror}.', f'{mirror.rsplit(".", 1)[0]}.')
    for component, counterpart in (parallels or {}).items():
        field = field.replace(f'{component}.', f'{counterpart}.')
    return re.sub(r'\.(Value|Unit|Begin|End)$|Unit$', '', field)


def differing_targets(rules, mirrors=frozenset(), paths=None, parallels=None):
    """{source name: {(field, source key), ...}} for each name that sources of different rules write, but the
    rules send to different fields: the same value in two places, or a rule to correct."""
    fields_by_name = defaultdict(set)
    for source, rule in rules.items():
        names = [name for name in source.split('.') if name.lower() not in ('value', 'unit', 'units', 'variant')]
        # a list item named by index is its own source: DM's Dimension[0].Scale is x's, Dimension[1].Scale y's
        indexed = [position for position, name in enumerate(names) if re.search(r'\[\d+\]$', name)]
        name = '.'.join(names[indexed[-1]:] if indexed else names[-1:]).lower()
        if not source.endswith('*') and len(name) > 2 and name not in GENERIC_SOURCE_NAMES:
            fields_by_name[name].update((target_field(target, mirrors, paths, parallels), source)
                                        for target in rule_targets(rule))
    return {name: entries for name, entries in fields_by_name.items()
            if len({field for field, _ in entries}) > 1 and len({source for _, source in entries}) > 1}


SYNTHETIC_MODEL = """
id: https://example.org/synthetic
name: synthetic
prefixes: {linkml: https://w3id.org/linkml/}
imports: [linkml:types, synthetic_extension]
default_range: string
classes:
  Instrument:
    tree_root: true
    attributes:
      ID: {identifier: true}
      Stage: {range: Stage, inlined: true}
  Stage:
    mixins: [StageExtension]
    attributes:
      ID: {identifier: true}
      RotationAngle: {range: float}
"""

SYNTHETIC_EXTENSION = """
id: https://example.org/synthetic/extension
name: synthetic_extension
prefixes: {linkml: https://w3id.org/linkml/}
imports: [linkml:types]
default_range: string
classes:
  Quantity:
    attributes:
      Value: {range: float}
      Unit: {}
  StageExtension:
    mixin: true
    attributes:
      Position: {range: StagePosition, inlined: true}
      RawPosition: {range: StagePosition, inlined: true}
      Rotation: {range: Quantity, inlined: true}
      Tilt: {range: Quantity, inlined: true}
  StagePosition:
    attributes:
      X: {range: Quantity, inlined: true}
      Tilt: {range: Quantity, inlined: true}
      Rot: {range: Quantity, inlined: true}
      BeginEnergy: {range: Quantity, inlined: true}
"""


class RepeatedFieldTest(unittest.TestCase):
    def test_a_shared_class_repeating_its_owner_is_found(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, text in (('synthetic', SYNTHETIC_MODEL), ('synthetic_extension', SYNTHETIC_EXTENSION)):
                with open(os.path.join(folder, f'{name}.yaml'), 'w', encoding='utf-8') as file:
                    file.write(text)
            paths = ModelPaths(os.path.join(folder, 'synthetic.yaml'))
            found = set(repeated_fields(paths, extension_schema='synthetic_extension'))
        self.assertEqual(found, {(f'Stage.{position}.{name}', f'Stage.{other}')
                                 for position in ('Position', 'RawPosition')
                                 for name, other in (('Rot', 'Rotation'), ('Rot', 'RotationAngle'),
                                                     ('Tilt', 'Tilt'))})

    def test_names_cut_short_within_a_word_are_the_same(self):
        self.assertTrue(same_name('Rot', 'Rotation'))
        self.assertTrue(same_name('Tilt', 'Tilt'))
        self.assertFalse(same_name('Begin', 'BeginEnergy'))
        self.assertFalse(same_name('Tilt', 'TiltBeta'))

    def test_no_field_of_the_model_repeats_one_above_it(self):
        self.assertEqual(repeated_fields(ModelPaths(), mirrors=MIRRORS), [])


class DifferingTargetTest(unittest.TestCase):
    def test_a_source_name_sent_to_two_fields_is_found(self):
        rules = {
            'Stage.StagePosX': {'target': 'MechanicalStage.Position.X.Value', 'unit': 'mm'},
            'CameraSettingDefinition.StagePosX': {'target': 'Plane.PositionX', 'unit': 'm'},
            'Stage.X.value': 'Plane.PositionX',
            'Stage.X.units': 'Plane.PositionXUnit',
            'RawStage.Rot.value': 'Plane.RawStage.Rotation',
            'Stage.Rot.value': 'Plane.Rotation',
            'MPP': ['Pixels.PhysicalSizeX', 'Pixels.PhysicalSizeY'],
            'Stage.*': 'MechanicalStage',
            'Beam.*': 'Image.ElectronBeamSettings',
        }
        self.assertEqual(set(differing_targets(rules, mirrors=MIRRORS)), {'stageposx'})

    def test_a_parallel_components_fields_are_its_counterparts(self):
        rules = {'EBeam.BeamCurrent': 'Image.ElectronBeamSettings.Current.Value',
                 'IBeam.BeamCurrent': 'Image.IonBeamSettings.Current.Value'}
        self.assertEqual(set(differing_targets(rules)), {'beamcurrent'})
        self.assertEqual(differing_targets(rules, parallels=PARALLELS), {})

    def test_the_rules_send_each_source_name_to_one_field(self):
        with open(DEFAULT_MAPPINGS_FILE, encoding='utf-8') as file:
            rules = json.load(file)
        differing = differing_targets(rules, mirrors=MIRRORS, paths=ModelPaths(), parallels=PARALLELS)
        self.assertEqual({name: sorted(entries) for name, entries in differing.items()
                          if name not in KNOWN_DIFFERING_SOURCE_NAMES}, {})
        self.assertEqual(KNOWN_DIFFERING_SOURCE_NAMES - set(differing), set(),
                         'a known difference is resolved: take it off the list')


if __name__ == '__main__':
    unittest.main()
