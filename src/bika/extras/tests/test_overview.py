# -*- coding: utf-8 -*-
import unittest

from bika.extras.browser.overrides.overview import installed_versions
from pkg_resources import Distribution


class TestOverview(unittest.TestCase):

    def setUp(self):
        self.profiles = {"bika.ui:default": ("1", "0", "3"),
                         "senaite.core:default": ("2777",),
                         "senaite.storage:default": ("2714",),
                         "other:default": ("1000",)}
        self.packages = [Distribution(project_name=name, version=version)
                         for name, version in [("other", "1.0"),
                                               ("bika.ui", "1.0.2"),
                                               ("senaite.storage", "2.7.0"),
                                               ("bika.reports", "1.0.2"),
                                               ("senaite.core", "2.7.0")]]

    def getLastVersionForProfile(self, profile):
        return self.profiles.get(profile, "unknown")

    def test_installed_profiles_only(self):
        self.assertEqual(installed_versions(self, self.packages), [
            "senaite.core 2.7.0 (2777)",
            "senaite.storage 2.7.0 (2714)",
            "bika.ui 1.0.2 (1.0.3)"])

    def test_installed_version_can_lag_behind_code(self):
        self.profiles["senaite.core:default"] = ("2715",)
        self.assertEqual(installed_versions(self, self.packages)[0],
                         "senaite.core 2.7.0 (2715)")
