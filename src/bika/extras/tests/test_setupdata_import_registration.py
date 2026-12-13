# -*- coding: utf-8 -*-
import unittest

import bika.extras
from bika.extras.browser.overrides.setupdata import Sample_Points
from bika.extras.samplepoint import BEHAVIOR
from bika.extras.samplepoint import ISamplePointRegistration
from bika.extras.tests.test_setupdata_import import Loader
from bika.extras.upgrade.v01_00_005 import upgrade
from bika.lims import api
from openpyxl import Workbook
from plone.app.testing import FunctionalTesting
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from senaite.core.tests.layers import BASE_LAYER_FIXTURE


class RegistrationLayer(PloneSandboxLayer):
    defaultBases = (BASE_LAYER_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        self.loadZCML(package=bika.extras, name="samplepoint.zcml")


class TestRegistration(unittest.TestCase):
    layer = FunctionalTesting(bases=(RegistrationLayer(),),
                              name="Extras:Registration")

    def setUp(self):
        self.portal = self.layer["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.folder = self.portal.setup.samplepoints

    def test_existing_number_survives_upgrade(self):
        point = api.create(self.folder, "SamplePoint", title="Intake")
        point.registration_number = u"0012"
        upgrade(self.portal.portal_setup)
        upgrade(self.portal.portal_setup)
        fti = self.portal.portal_types["SamplePoint"]
        self.assertEqual(1, fti.behaviors.count(BEHAVIOR))
        self.assertEqual(u"0012", point.registration_number)

    def test_compact_workbook(self):
        upgrade(self.portal.portal_setup)
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Sample Points"
        sheet.append(["Client", "Sample Point", "Registration number",
                      "Sample Type"])
        sheet.append(["", "Outlet", 123.0, ""])
        Sample_Points(self.portal)(Loader(self.portal), workbook,
                                   "bika.extras", "uploaded")
        point, = [p for p in self.folder.objectValues()
                  if p.Title() == "Outlet"]
        self.assertEqual([], point.getSampleTypes())
        registration = ISamplePointRegistration(point)
        self.assertEqual(u"123", registration.registration_number)

    def test_only_link_existing_sample_types(self):
        upgrade(self.portal.portal_setup)
        types = self.portal.setup.sampletypes
        existing = api.create(types, "SampleType", title="Pond Water")
        api.create(types, "SampleType", title="Tank Water")
        api.create(types, "SampleType", title="Tank  Water")
        before = set(types.objectIds())
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Sample Points"
        sheet.append(["Client", "Sample Point", "Registration number",
                      "Sample Type"])
        sheet.append(["", "Matched", "001", "pond water"])
        sheet.append(["", "Ambiguous", "004", "Tank Water"])
        sheet.append(["", "Partial", "002", "Pond"])
        sheet.append(["", "Missing", "003", "Unknown type"])
        Sample_Points(self.portal)(Loader(self.portal), workbook,
                                   "bika.extras", "uploaded")
        points = {p.Title(): p for p in self.folder.objectValues()}
        self.assertEqual([existing], points["Matched"].getSampleTypes())
        self.assertEqual([], points["Ambiguous"].getSampleTypes())
        self.assertEqual([], points["Partial"].getSampleTypes())
        self.assertEqual([], points["Missing"].getSampleTypes())
        self.assertEqual(before, set(types.objectIds()))

    def test_listing_and_reports(self):
        from bika.coa.reportview import ReportView
        from bika.extras.interfaces import IBikaExtrasLayer
        from senaite.app.listing.interfaces import IListingViewAdapter
        from senaite.core.browser.controlpanel.samplepoints.view import (
            SamplePointsView)
        from zope.component import subscribers
        from zope.interface import alsoProvides
        from zope.interface import noLongerProvides

        upgrade(self.portal.portal_setup)
        point = api.create(self.folder, "SamplePoint", title="Pond")
        point.registration_number = u"AB-012"
        report = ReportView()
        self.assertEqual(u"AB-012", report.get_registration_number(point))
        self.assertEqual(u"", report.get_registration_number(None))
        request = api.get_request()
        alsoProvides(request, IBikaExtrasLayer)
        self.addCleanup(noLongerProvides, request, IBikaExtrasLayer)
        listing = SamplePointsView(self.folder, request)
        adapters = subscribers((listing, self.folder), IListingViewAdapter)
        item = {}
        for adapter in adapters:
            adapter.before_render()
            item = adapter.folder_item(point, item, 0)
        self.assertEqual(u"AB-012", item["RegistrationNumber"])
        for state in listing.review_states:
            self.assertEqual(1, state["columns"].count("RegistrationNumber"))

    def test_profile_and_forms(self):
        from pkg_resources import resource_filename
        from Products.CMFCore.exportimport.typeinfo import importTypesTool
        from Products.GenericSetup.context import DirectoryImportContext
        from plone.dexterity.browser.edit import DefaultEditForm
        from senaite.core.browser.dexterity.add import DefaultAddForm

        tool = self.portal.portal_setup
        fti = self.portal.portal_types["SamplePoint"]
        original = tuple(fti.behaviors)
        path = resource_filename("bika.extras", "profiles/default")
        for _ in range(2):
            importTypesTool(DirectoryImportContext(tool, path))
        self.assertEqual(original + (BEHAVIOR,), tuple(fti.behaviors))

        def registration_key(form):
            form.updateFieldsFromSchemata()
            key, = [name for name in form.fields
                    if name.split(".")[-1] == "registration_number"]
            return key

        request = api.get_request()
        add = DefaultAddForm(self.folder, request, fti)
        key = registration_key(add)
        point = add.create({"title": u"Intake", key: u"0012"})
        self.assertEqual(u"0012", point.registration_number)
        edit = DefaultEditForm(point.__of__(self.folder), request)
        edit.portal_type = point.portal_type
        key = registration_key(edit)
        from z3c.form.form import applyChanges
        applyChanges(edit, edit.context, {key: u"0099"})
        self.assertEqual(u"0099", point.registration_number)
