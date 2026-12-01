# -*- coding: utf-8 -*-

from bika.extras import is_installed


def default_first(values, default, key=None):
    """Move the default to the front while preserving the remaining order."""
    if not default or len(values) < 2:
        return values
    if key is None:
        return sorted(values, key=lambda value: value != default)
    return sorted(values, key=lambda value: key(value) != default)


def getRawMethods(self):
    methods = self.getField("Methods").getRaw(self)
    if not is_installed():
        return methods
    default = self.getField("Method").getRaw(self)
    return default_first(methods, default)


def getRawInstruments(self):
    instruments = self.getField("Instruments").getRaw(self)
    if not is_installed():
        return instruments
    default = self.getField("Instrument").getRaw(self)
    return default_first(instruments, default)
