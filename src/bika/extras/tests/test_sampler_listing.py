# -*- coding: utf-8 -*-
import unittest

from bika.extras.browser.listingview import samples


class Listing(object):
    def __init__(self):
        self.columns = {"getSampler": {"toggle": True}}
        self.review_states = []

    def user_fullname(self, name):
        return {"asmith": "Ada Smith"}[name]


class Brain(object):
    def __init__(self, sampler):
        self.getSampler = sampler


class TestSamplerListing(unittest.TestCase):

    def setUp(self):
        self.listing = Listing()
        self.adapter = samples.SamplesListingViewAdapter(self.listing, None)

    def test_hidden_by_default(self):
        self.addCleanup(setattr, samples, "is_installed", samples.is_installed)
        samples.is_installed = lambda: True
        self.adapter.before_render()
        self.assertFalse(self.listing.columns["getSampler"]["toggle"])

    def test_stored_sampler_without_workflow(self):
        item = {"replace": {}}
        self.adapter.update_sampler(Brain("asmith"), item)
        self.assertEqual("asmith", item["getSampler"])
        self.assertEqual("Ada Smith", item["replace"]["getSampler"])

    def test_no_prefill_or_sampler_editor(self):
        item = {
            "getSampler": "current_user",
            "replace": {},
            "required": ["getSampler", "getDateSampled"],
            "allow_edit": ["getSampler", "getDateSampled"],
            "choices": {"getSampler": ["current_user"], "other": ["value"]},
        }
        self.adapter.update_sampler(Brain(None), item)
        self.assertEqual("", item["getSampler"])
        self.assertEqual(["getDateSampled"], item["required"])
        self.assertEqual(["getDateSampled"], item["allow_edit"])
        self.assertEqual({"other": ["value"]}, item["choices"])
