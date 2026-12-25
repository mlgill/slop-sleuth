# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Build the marking face used for the newspaper comparison."""

from build import HERE
from profiles import DEFAULT as DEFAULT
from profiles import FEATURES as FEATURES
from profiles import QUALITY as QUALITY
from profiles import compile_face

ASSET = HERE / "SlopSleuthSelect.ttf"

if __name__ == "__main__":
    compile_face("Slop Sleuth - Select", FEATURES).save(ASSET)
