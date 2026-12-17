# -*- coding: utf-8 -*-
from Acquisition import aq_base
from Products.Archetypes.Storage.annotation import AnnotationStorage
from bika.extras import _
from bika.lims import api
from plone.autoform import directives
from plone.autoform.interfaces import IFormFieldProvider
from plone.supermodel import model
from zope import schema
from zope.interface import implementer, provider


@provider(IFormFieldProvider)
class IWorksheetSettings(model.Schema):
    model.fieldset("appearance", label=_(u"Appearance"),
                   fields=["worksheet_title"])
    directives.write_permission(worksheet_title="cmf.ManagePortal")
    worksheet_title = schema.Bool(
        title=_(u"Worksheet Title"),
        description=_(u"Show analysis categories in worksheet titles."),
        required=False, default=False)


@provider(IFormFieldProvider)
class IAnalysisSettings(model.Schema):
    model.fieldset("analyses", label=_(u"Analyses"),
                   fields=["can_change_analysis_keyword"])
    directives.write_permission(can_change_analysis_keyword="cmf.ManagePortal")
    can_change_analysis_keyword = schema.Bool(
        title=_(u"Can Change Analysis Keyword"),
        description=_(u"Allow editing analysis service keywords even when "
                      u"active analyses use them."),
        required=False, default=False)


def stored_flag(name):
    def get(self):
        return aq_base(self.context).__dict__.get(name, False)

    def set(self, value):
        setattr(self.context, name, value)
    return property(get, set)


@implementer(IAnalysisSettings)
class AnalysisSettings(object):
    def __init__(self, context):
        self.context = context

    can_change_analysis_keyword = stored_flag("can_change_analysis_keyword")


@implementer(IWorksheetSettings)
class WorksheetSettings(object):
    def __init__(self, context):
        self.context = context

    worksheet_title = stored_flag("worksheet_title")


def worksheet_settings():
    return IWorksheetSettings(api.get_senaite_setup(), None)


def analysis_settings():
    return IAnalysisSettings(api.get_senaite_setup(), None)


def migrate_settings(portal):
    """Prefer explicit AT settings over the old DX placeholder defaults."""
    setup = aq_base(portal.setup)
    legacy = portal.bika_setup
    for old, new in (("WorksheetTitle", "worksheet_title"),
                     ("CanChangeAnalysisKeyword", "can_change_analysis_keyword")):
        if new in setup.__dict__:
            continue
        try:
            value = AnnotationStorage().get(old, legacy)
        except AttributeError:
            value = aq_base(legacy).__dict__.get(old, setup.__dict__.get(old))
        if value is not None:
            setattr(setup, new, value in (True, "1", "True", "true", "on"))
