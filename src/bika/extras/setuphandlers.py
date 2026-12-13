# -*- coding: utf-8 -*-

from Products.CMFPlone.interfaces import INonInstallable
from zope.interface import implementer

from bika.lims import api
from senaite.core.catalog import SETUP_CATALOG, WORKSHEET_CATALOG
from senaite.core.content.worksheettemplate import IWorksheetTemplateSchema
from senaite.core.setuphandlers import setup_other_catalogs

from bika.extras import _
from bika.extras import PRODUCT_NAME
from bika.extras import logger
from bika.extras.samplepoint import enable_registration

# Tuples of (catalog, index_name, index_attribute, index_type)
INDEXES = [
    (SETUP_CATALOG, "category_sort_key", "", "KeywordIndex"),
    (WORKSHEET_CATALOG, "getAnalysesCategories", "", "KeywordIndex"),
]

# Tuples of (catalog, column_name)
COLUMNS = [
    (WORKSHEET_CATALOG, "getAnalysesCategories"),
]


@implementer(INonInstallable)
class HiddenProfiles(object):

    def getNonInstallableProfiles(self):
        """Hide uninstall profile from site-creation and quickinstaller."""
        return [
            'bika.extras:uninstall',
        ]


def setup_handler(context):
    """Generic setup handler"""
    if context.readDataFile("{}.txt".format(PRODUCT_NAME)) is None:
        return

    logger.info("{} setup handler [BEGIN]".format(PRODUCT_NAME.upper()))
    portal = context.getSite()

    # Setup catalogs
    setup_catalogs(portal)
    setup(portal)

    logger.info("{} setup handler [DONE]".format(PRODUCT_NAME.upper()))


def post_install(context):
    """Post install script"""
    # Do something at the end of the installation of this package.


def uninstall(context):
    """Uninstall script"""
    from bika.extras.samplepoint import BEHAVIOR
    fti = context.aq_inner.aq_parent.portal_types.get("SamplePoint")
    if fti is not None and BEHAVIOR in fti.behaviors:
        fti.behaviors = tuple(b for b in fti.behaviors if b != BEHAVIOR)


def setup_catalogs(portal):
    """Setup catalogs"""
    setup_other_catalogs(portal, indexes=INDEXES, columns=COLUMNS)


def setup(portal):
    enable_registration(portal)
    setup = portal['setup']
    if not hasattr(setup, "CanChangeAnalysisKeyword"):
        setup.CanChangeAnalysisKeyword = False
    if not hasattr(setup, "WorksheetTitle"):
        setup.WorksheetTitle = False

    setup.title = _("Bika Setup")
    setup.reindexObject()

    pt = api.get_tool("portal_types", context=portal)
    fti = pt.get("Setup")
    fti.title = _("Bika Setup")

    fti = pt.get("WorksheetTemplate")
    fti.title = u"Method"

    # WorksheetTemplate
    wt_schema = IWorksheetTemplateSchema
    restrict_to_method_field = wt_schema["restrict_to_method"]
    restrict_to_method_field.title = _("Method")

    logger.info("BIKA.EXTRAS setup [DONE]")
