"""Deprecated Python imports. Use slop_sleuth instead."""

import sys
from importlib import import_module
from pkgutil import walk_packages

from slop_sleuth import *  # noqa: F403
from slop_sleuth import __all__ as __all__

# Deprecated aliases for slop_sleuth and its rules. Reuse the actual modules
# so old pickles, rule classes and the registry keep a single identity.
for _name in (
    "annotations",
    "config",
    "document",
    "engine",
    "markdown",
    "models",
    "rules",
    "scoring",
    "version",
):
    globals()[_name] = sys.modules[f"{__name__}.{_name}"] = import_module(
        f"slop_sleuth.{_name}"
    )
for _info in walk_packages(globals()["rules"].__path__, "slop_sleuth.rules."):
    sys.modules[_info.name.replace("slop_sleuth.", "slop_guard.", 1)] = import_module(
        _info.name
    )
