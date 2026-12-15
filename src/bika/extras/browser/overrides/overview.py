# -*- coding: utf-8 -*-
import pkg_resources

from bika.lims import api
from senaite.core.browser.controlpanel.overview import CORE_PACKAGE
from senaite.core.browser.controlpanel.overview import OverviewControlPanel


def installed_versions(setup, distributions):
    """Show package versions with installed GenericSetup versions in brackets."""
    packages = [dist for dist in distributions
                if dist.project_name.startswith(("senaite.", "bika."))]
    packages.sort(key=lambda dist: (dist.project_name != CORE_PACKAGE,
                                    dist.project_name.startswith("bika."),
                                    dist.project_name))
    versions = []
    for dist in packages:
        name = dist.project_name
        profile = setup.getLastVersionForProfile(name + ":default")
        if not profile or profile == "unknown":
            continue
        if isinstance(profile, (tuple, list)):
            profile = ".".join(map(str, profile))
        versions.append("{} {} ({})".format(name, dist.version, profile))
    return versions


class BikaOverviewControlPanel(OverviewControlPanel):

    def senaite_versions(self):
        return installed_versions(api.get_tool("portal_setup"),
                                  pkg_resources.working_set)
