# -*- coding: utf-8 -*-
from bika.extras.config import PROFILE_ID
from bika.extras.setuphandlers import post_install


def upgrade(tool):
    tool.runImportStepFromProfile(PROFILE_ID, "typeinfo",
                                  run_dependencies=False)
    post_install(tool)
