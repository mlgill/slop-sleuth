# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.61.1", "uharfbuzz==0.53.3", "slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Build the marking face used for the newspaper comparison."""

from build import HERE
from profiles import PROFILES, compile_face

DEFAULT = PROFILES["default"]
QUALITY = PROFILES["writing_quality"] | {
    "substantial_prose_style": PROFILES["professional-email"]["substantial_prose_style"]
}
FEATURES = {"ss01": DEFAULT, "ss02": QUALITY, "ss03": DEFAULT | QUALITY}
ASSET = HERE / "SlopSleuthSelect.ttf"

if __name__ == "__main__":
    compile_face("Slop Sleuth - Select", FEATURES).save(ASSET)
