# -*- coding: utf-8 -*-
from plone.autoform.interfaces import IFormFieldProvider
from plone.supermodel import model
from senaite.core.content.samplepoint import ISamplePointSchema
from zope import schema
from zope.interface import provider

from bika.extras import _

BEHAVIOR = "bika.extras.samplepoint_registration"


@provider(IFormFieldProvider)
class ISamplePointRegistration(model.Schema):
    """Store the number on the point itself, including legacy values."""

    # Avoid duplicate fields while running with the custom core schema.
    if "registration_number" not in ISamplePointSchema:
        registration_number = schema.TextLine(
            title=_(u"Registration Number"), required=False)


def enable_registration(portal):
    fti = portal.portal_types["SamplePoint"]
    if BEHAVIOR not in fti.behaviors:
        fti.behaviors = tuple(fti.behaviors) + (BEHAVIOR,)
