# -*- coding: utf-8 -*-
import unittest

import bika.extras
from bika.extras.browser.overrides.overview import BikaOverviewControlPanel
from bika.extras.interfaces import IBikaExtrasLayer
from plone.app.testing import IntegrationTesting
from plone.app.testing import PloneSandboxLayer
from senaite.core.tests.layers import BASE_LAYER_FIXTURE
from zope.component import getMultiAdapter
from zope.interface import alsoProvides
from zope.publisher.browser import TestRequest


class OverviewLayer(PloneSandboxLayer):
    defaultBases = (BASE_LAYER_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        self.loadZCML(package=bika.extras, name="overrides.zcml")


class TestOverviewRegistration(unittest.TestCase):
    layer = IntegrationTesting(bases=(OverviewLayer(),), name="Extras:Overview")

    def test_version_overview(self):
        portal = self.layer["portal"]
        request = TestRequest()
        alsoProvides(request, IBikaExtrasLayer)
        view = getMultiAdapter((portal, request), name="overview-controlpanel")
        self.assertIsInstance(view, BikaOverviewControlPanel)
        portal.portal_setup.setLastVersionForProfile("senaite.core:default",
                                                      ("2777",))
        self.assertTrue(view.senaite_versions()[0].endswith(" (2777)"))
