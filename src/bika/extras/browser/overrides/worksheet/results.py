# -*- coding: utf-8 -*-

from bika.extras.settings import worksheet_settings
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from bika.lims import api
from senaite.core.browser.worksheets.worksheet.manage_results import (
    ManageResultsView as MRV
)
from senaite.core.catalog import WORKSHEET_CATALOG


class ManageResultsView(MRV):
    template = ViewPageTemplateFile("templates/results.pt")

    def getAnalysesCategories(self):
        settings = worksheet_settings()
        if not settings or not settings.worksheet_title:
            return

        query = {
            "UID": self.context.UID(),
        }
        brains = api.search(query, WORKSHEET_CATALOG)
        if not brains:
            return
        return ", ".join(brains[0].getAnalysesCategories)
