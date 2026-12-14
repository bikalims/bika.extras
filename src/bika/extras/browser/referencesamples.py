# -*- coding: utf-8 -*-
"""Reference sample expiration, independent of the listing context.
"""

from DateTime import DateTime
from bika.lims import api
from bika.lims import bikaMessageFactory as _
from bika.lims.api.security import check_permission
from bika.lims.browser import referencesample
from bika.lims.utils import get_fas_ico
from bika.lims.utils import get_image
from bika.lims.utils import get_link
from bika.lims.utils import get_link_for
from plone.app.layout.viewlets import ViewletBase
from senaite.core.api import hazard as hazard_api
from senaite.core.browser.controlpanel.suppliers import referencesamples
from senaite.core.i18n import translate as t
from senaite.core.permissions import ManageReference

EXPIRY_CHECKED = "senaite.core.reference_sample_expiry_checked"


def expire_samples():
    """Expire overdue current reference samples across all suppliers.

    The caller manages the transaction.
    """
    now = DateTime()
    query = {
        "portal_type": "ReferenceSample",
        "review_state": "current",
        "getExpiryDate": {"query": now, "range": "max"},
    }
    workflow = api.get_tool("portal_workflow")
    count = 0
    for brain in api.search(query, "senaite_catalog"):
        obj = api.get_object(brain)
        expiry = obj.getExpiryDate()
        if not expiry or expiry > now:
            continue
        if api.get_workflow_status_of(obj) != "current":
            continue
        workflow.doActionFor(obj, "expire")
        count += 1
    return count


class ReferenceSampleExpiryViewlet(ViewletBase):
    """Transition overdue samples when an authorized user loads a page.
    """

    def update(self):
        super(ReferenceSampleExpiryViewlet, self).update()
        # The shared layout also renders for tools such as portal_registry.
        if not api.is_object(self.context):
            return
        if not check_permission(ManageReference, self.context):
            return
        # CRM's alert viewlet can inherit this hook too. Check only once when
        # both viewlets are present in the same page request.
        if self.request.other.get(EXPIRY_CHECKED):
            return
        expire_samples()
        self.request.other[EXPIRY_CHECKED] = True

    def render(self):
        return ""


class ReadOnlyRows(object):

    def folderitem(self, obj, item, index):
        """Render expiry status without triggering workflow transitions."""
        obj = api.get_object(obj)

        url = api.get_url(obj)
        id = api.get_id(obj)

        item["ID"] = id
        item["replace"]["ID"] = get_link(url, value=id)
        item["DateSampled"] = self.ulocalized_time(
            obj.getDateSampled(), long_format=True)
        item["DateReceived"] = self.ulocalized_time(obj.getDateReceived())
        item["DateOpened"] = self.ulocalized_time(obj.getDateOpened())
        item["ExpiryDate"] = self.ulocalized_time(obj.getExpiryDate())
        expiry = obj.getExpiryDate()
        if expiry and expiry <= DateTime():
            item["after"]["ExpiryDate"] = get_fas_ico(
                "exclamation", title=t(_("Expired")), css_class="text-danger")

        manufacturer = obj.getManufacturer()
        item["replace"]["Manufacturer"] = get_link_for(manufacturer)

        supplier = api.get_parent(obj)
        item["replace"]["Supplier"] = get_link_for(supplier)

        ref_definition = obj.getReferenceDefinition()
        item["replace"]["Definition"] = get_link_for(ref_definition)

        # Icons
        after_icons = ''
        if obj.getBlank():
            after_icons += get_image(
                "blank.png", title=t(_("Blank")))
        for picto in hazard_api.get_pictograms_for_reference(obj):
            after_icons += hazard_api.render_pictogram_img(picto)
        if after_icons:
            item["after"]["ID"] = after_icons

        return item


class ReferenceSamplesView(ReadOnlyRows, referencesample.ReferenceSamplesView):
    pass


class SupplierReferenceSamplesView(
        ReadOnlyRows, referencesamples.SupplierReferenceSamplesView):
    pass
