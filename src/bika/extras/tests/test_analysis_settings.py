# -*- coding: utf-8 -*-
import unittest

from Products.Archetypes.Storage.annotation import AnnotationStorage
from bika.extras.settings import analysis_settings, migrate_settings, worksheet_settings
from bika.extras.testing import BIKA_EXTRAS_INTEGRATION_TESTING
from plone.app.testing import TEST_USER_ID, setRoles


class TestAnalysisSettings(unittest.TestCase):
    layer = BIKA_EXTRAS_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])

    def test_default_and_upgrade(self):
        settings = analysis_settings()
        worksheet = worksheet_settings()
        self.assertFalse(worksheet.worksheet_title)
        self.assertFalse(settings.can_change_analysis_keyword)
        self.portal.setup.WorksheetTitle = False
        self.portal.setup.CanChangeAnalysisKeyword = True
        AnnotationStorage().set("WorksheetTitle", self.portal.bika_setup, True)
        tool = self.portal.portal_setup
        profile = "bika.extras:default"
        tool.setLastVersionForProfile(profile, ("1", "0", "5"))
        tool.upgradeProfile(profile)
        self.assertEqual(tool.getLastVersionForProfile(profile), ("1", "0", "6"))
        self.assertTrue(worksheet.worksheet_title)
        self.assertTrue(settings.can_change_analysis_keyword)
        worksheet.worksheet_title = False
        self.assertTrue(settings.can_change_analysis_keyword)
        settings.can_change_analysis_keyword = False
        migrate_settings(self.portal)
        self.assertFalse(worksheet.worksheet_title)
        self.assertFalse(settings.can_change_analysis_keyword)

    def test_independent_settings(self):
        worksheet_settings().worksheet_title = True
        self.assertFalse(analysis_settings().can_change_analysis_keyword)
        analysis_settings().can_change_analysis_keyword = True
        self.assertTrue(worksheet_settings().worksheet_title)
        self.assertFalse(hasattr(worksheet_settings(), "can_change_analysis_keyword"))
        self.assertFalse(hasattr(analysis_settings(), "worksheet_title"))

    def test_keyword_override(self):
        from bika.extras.browser.overrides.adapters import AnalysisServiceEditForm

        class Form(AnalysisServiceEditForm):
            def __init__(self):
                pass

            def analysis_catalog(self, query):
                return [object()] if query["getKeyword"] == "used" else []

        form = Form()
        self.assertFalse(form.can_change_keyword("used"))
        self.assertTrue(form.can_change_keyword("free"))
        analysis_settings().can_change_analysis_keyword = True
        self.assertTrue(form.can_change_keyword("used"))
