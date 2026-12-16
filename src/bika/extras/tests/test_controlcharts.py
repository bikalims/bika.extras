# -*- coding: utf-8 -*-
from bika.extras.interfaces import IBikaExtrasLayer
from bika.extras.tests.test_overview_registration import OverviewLayer
from bika.lims import api
from plone.app.testing import FunctionalTesting
from plone.app.testing import TEST_USER_ID
from plone.app.testing import setRoles
from senaite.core.tests.base import BaseTestCase
from zope.component import getMultiAdapter
from zope.interface import alsoProvides


class TestControlCharts(BaseTestCase):
    layer = FunctionalTesting(bases=(OverviewLayer(),), name="Extras:Charts")

    def setUp(self):
        super(TestControlCharts, self).setUp()
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        alsoProvides(self.request, IBikaExtrasLayer)

    def check_listing(self, context, name):
        view = getMultiAdapter((context, self.request), name=name)
        view.update()
        view.before_render()
        view.get_folderitems()
        self.assertFalse(view.show_select_column)
        self.assertFalse(view.show_select_all_checkbox)
        self.assertNotIn("Hidden", view.columns)
        self.assertEqual([s["id"] for s in view.review_states], ["default"])
        state = view.review_states[0]
        self.assertNotIn("Hidden", state["columns"])
        self.assertIn("Result", state["columns"])
        self.assertIn("verified", state["contentFilter"]["review_state"])
        self.assertNotIn("retracted", state["contentFilter"]["review_state"])

    def test_reference_sample(self):
        supplier = api.create(self.portal.setup.suppliers, "Supplier",
                              Name="Supplier")
        sample = api.create(supplier, "ReferenceSample", title="QC")
        self.check_listing(sample, "table_referenceanalyses")

    def test_instrument(self):
        instrument = api.create(self.portal.bika_setup.bika_instruments,
                                "Instrument", title="Instrument")
        self.check_listing(instrument, "table_instrument_referenceanalyses")
