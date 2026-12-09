# Load only requested music commands, basic playback controls, and sudo global-ban tools.
# Unlisted plugin source files remain in the repository but are not imported.
from pathlib import Path

_ALLOWED_MODULES = {
    ".admins.auth",
    ".admins.callback",
    ".admins.pause",
    ".admins.resume",
    ".admins.seek",
    ".admins.skip",
    ".admins.speed",
    ".admins.stop",
    ".bot.help",
    ".bot.start",
    ".play.channel",
    ".play.play",
    ".sudo.gban",
}

_ROOT = Path(__file__).parent
ALL_MODULES = sorted(
    "." + str(path.relative_to(_ROOT)).replace("/", ".")[:-3]
    for path in _ROOT.glob("*/*.py")
    if path.name != "__init__.py"
    and "." + str(path.relative_to(_ROOT)).replace("/", ".")[:-3] in _ALLOWED_MODULES
)
__all__ = ALL_MODULES + ["ALL_MODULES"]
