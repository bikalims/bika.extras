# -*- coding: utf-8 -*-
from bika.extras.samplepoint import enable_registration


def upgrade(tool):
    """Reuse the existing registration_number attribute without copying data."""
    enable_registration(tool.aq_inner.aq_parent)
