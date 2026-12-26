#!/usr/bin/env python3
"""Regressions for upstream imports/plugins moving the Android DSL block."""

import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('configure_ndk', Path(__file__).with_name('configure-android-ndk.py'))
ndk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ndk)


class NdkConfigurationTests(unittest.TestCase):
    def test_upstream_imports_and_plugins_do_not_change_placement(self):
        prefix = ('import com.android.build.api.variant.BuildConfigField\n'
                  'import com.android.build.api.variant.FilterConfiguration\n\n'
                  'plugins {\n    alias(libs.plugins.android.application)\n'
                  '    alias(libs.plugins.kotlin.compose)\n'
                  '    id("com.jaredsburrows.license")\n}\n\n')
        source = prefix + 'android {\n    namespace = "com.v2ray.ang"\n}\n'
        result = ndk.configure(source, '28.2.13676358')
        self.assertTrue(result.startswith(prefix + 'android {\n    ndkVersion = "28.2.13676358"\n'))
        self.assertNotIn('ndkVersion', result[:result.index('android {')])
        self.assertEqual(ndk.configure(result, '28.2.13676358'), result)

    def test_existing_upstream_property_is_replaced_once(self):
        source = ('android {\n    namespace = "com.v2ray.ang"\n'
                  '    compileSdk {\n        version = release(37)\n    }\n'
                  '    ndkVersion = providers.gradleProperty("NDK_VERSION").getOrElse("30.0.16248370")\n'
                  '}\n\ndependencies {\n    implementation(libs.core)\n}\n')
        result = ndk.configure(source, '28.2.13676358')
        self.assertEqual(result.count('ndkVersion ='), 1)
        self.assertIn('    ndkVersion = "28.2.13676358"\n}', result)
        self.assertTrue(result.endswith('dependencies {\n    implementation(libs.core)\n}\n'))

    def test_unknown_or_ambiguous_layout_fails(self):
        sources = [
            'plugins {}\n',
            'android {\n',
            'android {}\nandroid {}\n',
            '    ndkVersion = "28.2.13676358"\nandroid {\n}\n',
            'android {\n    ndkVersion = "27.0.1"\n    ndkVersion = "28.0.1"\n}\n',
        ]
        for source in sources:
            with self.subTest(source=source), self.assertRaises(ValueError):
                ndk.configure(source, '28.2.13676358')


if __name__ == '__main__':
    unittest.main()
