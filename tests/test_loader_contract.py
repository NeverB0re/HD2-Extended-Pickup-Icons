"""Run the published Boot 0.13.4 classifier on our actual inlined addon."""
from pathlib import Path
import sys

from test_extended_pickup_icons_range import Case, AVATAR, SAMPLE, unit
from test_settings import BACKEND
import build

sys.path.insert(0, str(Path(build.HERE) / 'tools'))
from count_calls import source_from_zip


class LoaderContractTests(Case):
    def route(self, source):
        fixture = Path(__file__).parent / 'fixtures/boot_0_13_4_classifier.lua'
        classifier = self.lua.execute(fixture.read_text(encoding='utf-8-sig'))
        return classifier(source)

    def test_public_261_reproduces_boot_claim_and_failed_chef_helper_start(self):
        public = source_from_zip(Path(build.HERE) / 'release/Extended Pickup Icons Range v2.6.1.zip')
        self.assertFalse(self.route(public))
        self.mod = self.lua.execute(public, build.RESOURCE)  # Boot/require supplies the resource name.
        self.assertEqual(self.mod.status, 'no Chef Shared Loader')
        self.assertEqual(len(list(self.fake.options.values())), 0)

    def test_current_source_is_explicitly_delegated_before_boot_can_start_it(self):
        declaration = '-- HD2-Requires: chef-shared-loader >= 1.4.0'
        self.assertIn(declaration, self.source[:1200])
        self.assertTrue(self.route(self.source))

    def test_delegated_start_has_native_settings_and_keeps_saved_distances(self):
        self.assertTrue(self.route(self.source))
        backend = self.lua.execute(BACKEND, self.lua.table_from({'epir.samples.common.distance': 120}))
        for name in ('option', 'get', 'set', 'on_change', 'has'):
            self.fake.chef[name] = backend.chef[name]
        self.set_units(AVATAR, [unit(0)], loaded=False)
        self.set_units(SAMPLE, [unit(70)])
        self.load()  # Chef supplies its own helper table after the handoff.
        self.settle()
        self.assertGreater(len(list(backend.rows.values())), 100)
        self.assertEqual(len(list(self.fake.options.values())), 0)
        self.assertEqual(self.dots(), 1)
        self.assertEqual(self.mod.dots[1].range, 120)

    def test_mdl3_pre_execution_does_not_poison_chef_handoff(self):
        for kind in ('none', 'string', 'empty_table'):
            with self.subTest(arg=kind):
                self.setUp()
                arg = None if kind == 'none' else (build.RESOURCE if kind == 'string' else self.lua.table())
                early = self.lua.execute(self.source, arg)
                self.assertEqual(early.status, 'no Chef Shared Loader')
                self.assertIsNone(self.lua.globals().ExtendedPickupIconsRange)
                backend = self.lua.execute(BACKEND, self.lua.table_from({'epir.samples.common.distance': 95}))
                for name in ('option', 'get', 'set', 'on_change', 'has'):
                    self.fake.chef[name] = backend.chef[name]
                self.set_units(AVATAR, [unit(0)], loaded=False)
                self.set_units(SAMPLE, [unit(70)])
                self.load()
                self.assertEqual(self.mod.status, 'running')
                self.assertIsNotNone(self.lua.globals().ExtendedPickupIconsRange)
                self.assertGreater(len(list(backend.rows.values())), 100)
                self.settle()
                self.assertEqual(self.dots(), 1)
                self.assertEqual(self.mod.dots[1].range, 95)

    def test_partial_chef_table_does_not_poison_subsequent_chef_handoff(self):
        partial = self.lua.eval('{ log = function() end, camera = function() end }')
        early = self.lua.execute(self.source, partial)
        self.assertIn('Chef Shared Loader without', early.status)
        self.assertIsNone(self.lua.globals().ExtendedPickupIconsRange)
        self.set_units(AVATAR, [unit(0)], loaded=False)
        self.set_units(SAMPLE, [unit(40)])
        self.load()
        self.assertEqual(self.mod.status, 'running')
        self.settle()
        self.assertEqual(self.dots(), 1)

    def test_duplicate_chef_load_returns_existing_running_instance(self):
        self.load()
        first = self.mod
        second = self.lua.execute(self.source, self.fake.chef)
        self.assertEqual(second.status, 'running')
        self.assertTrue(self.lua.eval('function(a, b) return rawequal(a, b) end')(first, second))
