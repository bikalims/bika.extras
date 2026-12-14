"""Treat empty or malformed legacy sticker settings as unset."""


def settings(sample_type):
    rows = sample_type.getAdmittedStickerTemplates()
    if isinstance(rows, (list, tuple)) and rows and isinstance(rows[0], dict):
        return rows[0]
    return {}


def getAdmittedStickers(self):
    return settings(self).get("admitted") or []


def getDefaultSmallSticker(self):
    return settings(self).get("small_default")


def getDefaultLargeSticker(self):
    return settings(self).get("large_default")
