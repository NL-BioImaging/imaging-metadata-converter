"""Metadata unlike the examples converts and exports without error and loses nothing: the examples with their
values swapped for odd ones (empty, null, text where a number is expected, numbers out of range) or their lists
cut short, as a file from an unknown instrument or software version may hold them, and a few unusual shapes."""
import glob
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, 'scripts')
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from dataset_exporter import default_exporter
from imaging_metadata_converter import AcquisitionMetadataMapper
from imaging_metadata_converter.AcquisitionMetadataMapper import parse_combination
from test_no_data_loss import EXAMPLES_DIR, missing_from_dataset, missing_metadata

ODD_VALUES = (None, '', 'n/a', [], {}, -1, 'NaN', True, ' ', 0, 1e300, '9' * 40)
# each run swaps each value for another of ODD_VALUES
SHIFTS = 3


def soured(node, counter):
    """`node` with each leaf swapped for the next of ODD_VALUES, `counter` holding the count so far."""
    if isinstance(node, dict) and node:
        return {key: soured(value, counter) for key, value in node.items()}
    if isinstance(node, list) and node:
        return [soured(value, counter) for value in node]
    counter[0] += 1
    return ODD_VALUES[counter[0] % len(ODD_VALUES)]


def shortened(node):
    """`node` with each list cut to its first item: a [label, value, unit] list without its unit."""
    if isinstance(node, dict):
        return {key: shortened(value) for key, value in node.items()}
    if isinstance(node, list):
        return [shortened(value) for value in node[:1]]
    return node


class RobustnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapper = AcquisitionMetadataMapper()
        cls.exporter = default_exporter()
        cls.examples = {os.path.basename(path): json.load(open(path, encoding='utf-8'))
                        for path in sorted(glob.glob(os.path.join(EXAMPLES_DIR, '*.json')))}

    def assert_kept(self, source):
        converted = self.mapper.convert_metadata(json.loads(json.dumps(source)))
        problems = missing_metadata(source, converted)
        problems += missing_from_dataset(source, self.exporter.export(converted, 'source.json', '0' * 64))
        self.assertEqual(problems, [], '\n'.join(problems))

    def test_examples_with_odd_values(self):
        for name, example in self.examples.items():
            for shift in range(SHIFTS):
                with self.subTest(example=name, shift=shift):
                    self.assert_kept(soured(example, [shift]))

    def test_examples_with_lists_cut_short(self):
        for name, example in self.examples.items():
            with self.subTest(example=name):
                self.assert_kept(shortened(example))

    def test_unusual_shapes(self):
        nested = json.loads('{"Level":' * 60 + '1' + '}' * 60)
        for label, source in (('empty', {}), ('keys with dots', {'a.b': 1, 'Image': {'x.y': 2}}),
                              ('keys with brackets', {'x[0]': 1, 'PixelSpacing[0]': 3}), ('a key with a star', {'a*': 1}),
                              ('deeply nested', nested), ('non-ASCII', {'Größe µm': 'Ω'}),
                              ('lists in lists', {'items': [[1, [2, []]], {}]})):
            with self.subTest(source=label):
                self.assert_kept(source)

    def test_a_date_out_of_range_is_none(self):
        for text, date_format in (('NaN', 'filetime'), ('9' * 40, 'filetime'), ('9' * 40, 'unix')):
            with self.subTest(text=text, format=date_format):
                self.assertIsNone(parse_combination(text, date_format))


if __name__ == '__main__':
    unittest.main()
