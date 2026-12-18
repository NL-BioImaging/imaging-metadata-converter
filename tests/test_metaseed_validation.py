import glob
import os
import shutil
import sys
import tempfile
import unittest

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE_FILE = os.path.join(REPO_ROOT, 'profile', 'imaging.metaseed.yaml')
EXPORT_DIR = os.path.join(REPO_ROOT, 'export')
# copies of released profiles, named imaging-<version>.metaseed.yaml
BASELINE_DIR = os.path.join(REPO_ROOT, 'profile', 'baseline')

try:
    from metaseed.validators import validate as metaseed_validate
except ImportError:
    metaseed_validate = None

# the one kind of error the exports are known to have: LiMi's own required fields the sources do not state
REQUIRED_RULE = 'required_fields'
# metaseed reloads the profile and builds a model for every record it validates, minutes for all exports
VALIDATE_EXPORTS = os.environ.get('VALIDATE_EXPORTS') == '1'


@unittest.skipIf(metaseed_validate is None, 'metaseed is not installed')
class MetaseedValidationTest(unittest.TestCase):
    """Every exported dataset validates with metaseed itself against the generated profile, but for missing
    required fields: no type, format, constraint or unknown-field error."""

    @classmethod
    def setUpClass(cls):
        with open(PROFILE_FILE, encoding='utf-8') as file:
            profile = yaml.safe_load(file)
        cls.name, cls.version = profile['name'], profile['version']
        # metaseed finds profiles in its user data folder, from these variables
        cls.data_dir = tempfile.mkdtemp()
        specs_dir = os.path.join(cls.data_dir, 'metaseed', 'specs', cls.name, cls.version)
        os.makedirs(specs_dir)
        shutil.copy(PROFILE_FILE, os.path.join(specs_dir, 'profile.yaml'))
        cls.saved_environment = {key: os.environ.get(key) for key in ('LOCALAPPDATA', 'XDG_DATA_HOME')}
        os.environ['LOCALAPPDATA'] = cls.data_dir
        os.environ['XDG_DATA_HOME'] = cls.data_dir

    @classmethod
    def tearDownClass(cls):
        for key, value in cls.saved_environment.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(cls.data_dir, ignore_errors=True)

    @unittest.skipUnless(VALIDATE_EXPORTS, 'set VALIDATE_EXPORTS=1 to validate every export with metaseed')
    def test_exports_have_no_errors_but_missing_required_fields(self):
        export_files = sorted(glob.glob(os.path.join(EXPORT_DIR, '*.yaml')))
        self.assertTrue(export_files)
        for export_file in export_files:
            with self.subTest(dataset=os.path.basename(export_file)):
                with open(export_file, encoding='utf-8') as file:
                    dataset = yaml.safe_load(file)
                errors = metaseed_validate(dataset, 'OME', self.version, self.name)
                self.assertEqual([f'{error.field}: {error.message} ({error.rule})' for error in errors
                                  if error.rule != REQUIRED_RULE], [])

    def test_profile_declares_its_entities_in_containment_order(self):
        from metaseed.specs.ordering import is_in_containment_order
        from metaseed.specs.schema import ProfileSpec
        with open(PROFILE_FILE, encoding='utf-8') as file:
            self.assertTrue(is_in_containment_order(ProfileSpec.model_validate(yaml.safe_load(file))))

    def test_a_wrong_value_is_reported(self):
        # the check can fail: a value of the wrong type in an otherwise valid export
        with open(os.path.join(EXPORT_DIR, 'Delmic FAST-EM.yaml'), encoding='utf-8') as file:
            dataset = yaml.safe_load(file)
        dataset['Instrument'][0]['Manufacturer'] = 42
        errors = metaseed_validate(dataset, 'OME', self.version, self.name)
        self.assertTrue([error for error in errors if error.rule != REQUIRED_RULE])


def version_parts(version):
    return tuple(int(part) for part in version.split('.'))


@unittest.skipIf(metaseed_validate is None, 'metaseed is not installed')
class ProfileCompatibilityTest(unittest.TestCase):
    """The profile changes from the latest released one (profile/baseline) only as its version says: a change that
    can invalidate data valid before needs a new major version, any other change to the data a new minor one."""

    @staticmethod
    def read_profile(filename):
        from metaseed.specs.schema import ProfileSpec
        with open(filename, encoding='utf-8') as file:
            return ProfileSpec.model_validate(yaml.load(file, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)))

    def test_the_version_is_bumped_as_the_changes_require(self):
        from metaseed.specs.compare import compare_specs
        baselines = glob.glob(os.path.join(BASELINE_DIR, 'imaging-*.metaseed.yaml'))
        self.assertTrue(baselines)
        baseline = max(baselines, key=lambda path: version_parts(os.path.basename(path).split('-')[1].rsplit('.', 2)[0]))
        comparison = compare_specs(self.read_profile(baseline), self.read_profile(PROFILE_FILE))
        old, new = version_parts(comparison.old_version), version_parts(comparison.new_version)
        changes = '\n'.join(f'{change.compatibility.value}: {change.message}' for change in comparison.changes)
        if comparison.required_bump == 'major':
            self.assertGreater(new[0], old[0], f'breaking changes need a new major version:\n{changes}')
        if comparison.required_bump == 'minor':
            self.assertGreater(new[:2], old[:2], f'changes to the data need a new minor version:\n{changes}')

    def test_the_package_version_matches_the_model_version(self):
        from imaging_metadata_converter import __version__
        with open(PROFILE_FILE, encoding='utf-8') as file:
            model_version = yaml.load(file, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))['version']
        self.assertEqual(version_parts(__version__)[:2], version_parts(model_version)[:2])


if __name__ == '__main__':
    unittest.main()
