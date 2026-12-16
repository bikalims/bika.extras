# -*- coding: utf-8 -*-
from bika.lims.browser.instrument import InstrumentReferenceAnalysesView
from bika.lims.browser.referencesample import ReferenceAnalysesView


class ControlChartListingMixin(object):
    """Keep the standard valid results and omit row controls on QC charts."""

    def __init__(self, context, request, **kwargs):
        super(ControlChartListingMixin, self).__init__(context, request, **kwargs)
        self.show_select_column = False
        self.show_select_all_checkbox = False
        self.columns.pop("Hidden", None)
        self.review_states = [state for state in self.review_states
                              if state["id"] == "default"]
        for state in self.review_states:
            state["columns"] = [key for key in state["columns"]
                                if key != "Hidden"]

    def folderitems(self):
        items = super(ControlChartListingMixin, self).folderitems()
        # AnalysesView enables selection again when building editable rows.
        self.show_select_column = False
        return items


class SampleChartListing(ControlChartListingMixin, ReferenceAnalysesView):
    pass


class InstrumentChartListing(ControlChartListingMixin,
                             InstrumentReferenceAnalysesView):
    pass
