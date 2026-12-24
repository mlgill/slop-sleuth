"""Build the optional Mac droplet against this installation."""

import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from slop_sleuth.version import PACKAGE_VERSION


def install() -> None:
    """Install a locally compiled app without replacing an existing copy."""
    if sys.platform != "darwin":
        raise ValueError("The launcher needs macOS.")
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise ValueError("Install Pandoc before building the launcher.")
    apps = Path.home() / "Applications"
    apps.mkdir(exist_ok=True)
    target = apps / "Slop Sleuth Marked.app"
    if target.exists() or target.is_symlink():
        raise ValueError("Move the previous Slop Sleuth Marked.app to Trash first.")
    with tempfile.TemporaryDirectory(dir=apps) as tmp:
        bundle = Path(tmp) / target.name
        binaries = bundle / "Contents/MacOS"
        binaries.mkdir(parents=True)
        version = re.match(r"\d+(?:\.\d+){0,2}", PACKAGE_VERSION)
        if not version:
            raise ValueError("Expected a numeric package version.")
        info = {
            "CFBundleName": target.stem,
            "CFBundleIdentifier": "io.github.mlgill.slop-sleuth.marked",
            "CFBundleExecutable": "Sleuth",
            "CFBundlePackageType": "APPL",
            "CFBundleShortVersionString": version.group(),
            "CFBundleVersion": "1",
            "CFBundleDocumentTypes": [
                {
                    "CFBundleTypeName": "Text draft",
                    "CFBundleTypeRole": "Viewer",
                    "LSHandlerRank": "Alternate",
                    "CFBundleTypeExtensions": ["md", "txt"],
                }
            ],
            "Python": sys.executable,
            "PandocDirectory": str(Path(pandoc).absolute().parent),
        }
        (bundle / "Contents/Info.plist").write_bytes(plistlib.dumps(info))
        subprocess.run(
            [
                "/usr/bin/xcrun",
                "swiftc",
                Path(__file__).with_name("Launcher.swift"),
                "-o",
                binaries / "Sleuth",
            ],
            check=True,
        )
        subprocess.run(["/usr/bin/codesign", "--sign", "-", bundle], check=True)
        bundle.rename(target)
    print(target)
