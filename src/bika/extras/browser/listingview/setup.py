# -*- coding: utf-8 -*-

from zope.component import adapts
from zope.interface import implements

from bika.extras import is_installed
from senaite.app.listing.interfaces import IListingView
from senaite.app.listing.interfaces import IListingViewAdapter
from senaite.core.catalog import SETUP_CATALOG


class SetupTitleSortListingViewAdapter(object):
    adapts(IListingView)
    implements(IListingViewAdapter)

    def __init__(self, listing, context):
        self.listing = listing

    def before_render(self):
        if not is_installed() or self.listing.catalog != SETUP_CATALOG:
            return

        content_filter = self.listing.contentFilter
        if content_filter.get("sort_on") == "sortable_title":
            content_filter.setdefault("sort_order", "ascending")

    def folder_item(self, obj, item, index):
        return item
