# -*- coding: utf-8 -*-
import unittest

from bika.extras.browser.overrides.overview import format_version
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

    def test_matching_profiles(self):
        self.assertEqual(format_version("2.7.0", ("2700",)), "2.7.0")
        self.assertEqual(format_version("1.0", 1000), "1.0")
        self.assertEqual(format_version("1.0.1", [1, 0, 1]), "1.0.1")
        self.assertEqual(format_version("1.0.2", "1.0.2"), "1.0.2")

    def test_distinct_profiles_remain_visible(self):
        self.assertEqual(format_version("2.7.0", "2600"), "2.7.0 (2600)")
        self.assertEqual(format_version("1.0a1", "1001"), "1.0a1 (1001)")
        self.assertEqual(format_version("1.0.2", "2.7.2"), "1.0.2 (2.7.2)")

    def test_reports_consolidated_profile(self):
        self.profiles["bika.reports:default"] = ("1002",)
        versions = installed_versions(self, self.packages)
        self.assertIn("bika.reports 1.0.2", versions)
        self.profiles["bika.reports:default"] = ("1001",)
        versions = installed_versions(self, self.packages)
        self.assertIn("bika.reports 1.0.2 (1001)", versions)
        self.assertEqual(format_version("1.0.2", "1002", "other"),
                         "1.0.2 (1002)")

    def test_legacy_install_without_profile_history(self):
        class Installer(object):
            def isProductInstalled(self, name):
                return name == "senaite.timeseries"

        packages = [Distribution(project_name=name, version="1.0.0")
                    for name in ("senaite.timeseries", "senaite.clientdivisions",
                                 "senaite.multiwellplate")]
        self.assertEqual(installed_versions(self, packages, Installer()),
                         ["senaite.timeseries 1.0.0"])

    def test_only_first_twelve_installed_packages(self):
        names = ["bika.test%02d" % i for i in range(15)]
        packages = [Distribution(project_name=name, version="1.0")
                    for name in reversed(names)]
        for name in names[1:]:
            self.profiles[name + ":default"] = ("1000",)
        self.assertEqual(installed_versions(self, packages),
                         [name + " 1.0" for name in names[1:13]])
