# Load only the music bot's user-facing modules and required callbacks.
# Other plugin source files are kept in the repository but are not activated.
from pathlib import Path

_ALLOWED_MODULES = {
    ".admins.auth",
    ".admins.callback",
    ".admins.pause",
    ".admins.resume",
    ".admins.seek",
    ".admins.shuffle",
    ".admins.skip",
    ".admins.speed",
    ".admins.stop",
    ".admins.vcinfo",
    ".bot.help",
    ".bot.start",
    ".play.channel",
    ".play.live",
    ".play.play",
    ".play.playmode",
    ".sudo.gban",
}

ALL_MODULES = sorted(
    "." + str(path.relative_to(Path(__file__).parent)).replace("/", ".")[:-3]
    for path in Path(__file__).parent.glob("*/*.py")
    if path.name != "__init__.py"
    and "." + str(path.relative_to(Path(__file__).parent)).replace("/", ".")[:-3]
    in _ALLOWED_MODULES
)
__all__ = ALL_MODULES + ["ALL_MODULES"]
