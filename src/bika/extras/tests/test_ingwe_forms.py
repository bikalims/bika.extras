import unittest

from AccessControl import Unauthorized
from bika.extras.browser.overrides import dataimport
from bika.extras.browser.overrides.load_setup_data import LoadSetupData
from bika.extras.monkeys import sampletype


class TestStickers(unittest.TestCase):

    def test_invalid_settings(self):
        for value in (None, [], {}, [None], ["bad"]):
            self.getAdmittedStickerTemplates = lambda: value
            self.assertEqual(sampletype.getAdmittedStickers(self), [])
            self.assertIsNone(sampletype.getDefaultSmallSticker(self))
            self.assertIsNone(sampletype.getDefaultLargeSticker(self))

    def test_valid_settings(self):
        row = {"admitted": ["A", "B"], "small_default": "A",
               "large_default": "B"}
        self.getAdmittedStickerTemplates = lambda: [row]
        self.assertEqual(sampletype.getAdmittedStickers(self), ["A", "B"])
        self.assertEqual(sampletype.getDefaultSmallSticker(self), "A")
        self.assertEqual(sampletype.getDefaultLargeSticker(self), "B")


class TestImportFeedback(unittest.TestCase):

    def test_missing_workbook(self):
        request = type("Request", (), {"form": {}})()
        self.assertRaises(ValueError, LoadSetupData(None, request))

    def replace(self, obj, name, value):
        self.addCleanup(setattr, obj, name, getattr(obj, name))
        setattr(obj, name, value)

    def test_direct_setup_import_requires_manage_bika(self):
        class Request(dict):
            set = dict.__setitem__
            form = {"setupfile": True}

        self.replace(dataimport.api, "get_portal", lambda: None)
        self.replace(dataimport, "check_permission", lambda perm, obj: False)
        view = dataimport.ImportView(None, Request(submitted=True))
        self.assertRaises(Unauthorized, view)

    def test_failed_import_aborts_and_hides_traceback(self):
        messages = []
        aborted = []
        self.replace(dataimport.transaction, "abort",
                     lambda: aborted.append(1))
        self.replace(dataimport.logger, "exception", lambda msg: None)
        request = type("Request", (), {"form": {}})()
        form = dataimport.EditForm(None, request)
        form.add_status_message = lambda **kw: messages.append(kw)
        self.assertFalse(form.handle_data_import())
        self.assertEqual(aborted, [1])
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["level"], "danger")
        self.assertNotIn("Traceback", messages[0]["message"])

    def test_success_feedback(self):
        messages = []
        self.replace(dataimport, "LoadSetupData", lambda *args: lambda: None)
        form = dataimport.EditForm(None, None)
        form.add_status_message = lambda **kw: messages.append(kw)
        self.assertTrue(form.handle_data_import())
        self.assertEqual(messages[0]["title"], "Success")
        self.assertEqual(messages[0]["level"], "success")
