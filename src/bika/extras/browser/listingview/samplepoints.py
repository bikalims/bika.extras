# -*- coding: utf-8 -*-
from Acquisition import aq_base
from bika.extras import _
from bika.extras import is_installed
from bika.lims import api


class SamplePointsListingAdapter(object):

    def __init__(self, listing, context):
        self.listing = listing

    def before_render(self):
        if not is_installed():
            return
        key = "RegistrationNumber"
        self.listing.columns.setdefault(key, {
            "title": _(u"Registration Number"), "toggle": True})
        for state in self.listing.review_states:
            if key not in state["columns"]:
                state["columns"].append(key)

    def folder_item(self, obj, item, index):
        if is_installed() and "RegistrationNumber" not in item:
            point = aq_base(api.get_object(obj))
            item["RegistrationNumber"] = getattr(
                point, "registration_number", None) or u""
        return item
