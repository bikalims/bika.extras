# -*- coding: utf-8 -*-
import pkg_resources

from bika.lims import api
from senaite.core.browser.controlpanel.overview import OverviewControlPanel


def format_version(version, profile, package=None):
    """Omit duplicate versions and matching base profiles such as 2700."""
    if isinstance(profile, (tuple, list)):
        profile = ".".join(map(str, profile))
    else:
        profile = str(profile)
    if profile == version:
        return version
    # Reports 1.0.2 consolidated both legacy profile formats into 1002.
    if package == "bika.reports" and version == "1.0.2" and profile == "1002":
        return version
    parts = version.split(".")
    if len(parts) == 2:
        parts.append("0")
    if (len(parts) == 3 and parts[2] == "0" and parts[0].isdigit()
            and len(parts[1]) == 1 and parts[1].isdigit()
            and profile == parts[0] + parts[1] + "00"):
        return version
    return "{} ({})".format(version, profile)


def installed_versions(setup, distributions, installer=None):
    """Show the first 12 installed packages in overview order."""
    packages = [dist for dist in distributions
                if dist.project_name.startswith(("senaite.", "bika."))]
    packages.sort(key=lambda dist: (dist.project_name != "senaite.core",
                                    dist.project_name.startswith("bika."),
                                    dist.project_name))
    versions = []
    for dist in packages:
        name = dist.project_name
        profile = setup.getLastVersionForProfile(name + ":default")
        if not profile or profile == "unknown":
            # Older sites can have installed products without profile history.
            if installer is not None and installer.isProductInstalled(name):
                versions.append("{} {}".format(name, dist.version))
            continue
        version = format_version(dist.version, profile, name)
        versions.append("{} {}".format(name, version))
    return versions[:12]


class BikaOverviewControlPanel(OverviewControlPanel):

    def senaite_versions(self):
        return installed_versions(api.get_tool("portal_setup"),
                                  pkg_resources.working_set,
                                  api.get_tool("portal_quickinstaller"))
