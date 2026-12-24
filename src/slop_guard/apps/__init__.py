"""Deprecated launch modules. Use slop_sleuth.apps instead."""

import sys
from importlib import import_module

# Deprecated aliases for slop_sleuth.apps. Share the canonical server state.
for _name in ("cli", "fit", "hook", "mcp"):
    globals()[_name] = sys.modules[f"{__name__}.{_name}"] = import_module(
        f"slop_sleuth.apps.{_name}"
    )
