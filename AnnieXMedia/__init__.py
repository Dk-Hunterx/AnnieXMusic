from AnnieXMedia.core.bot import MusicBotClient
from AnnieXMedia.core.dir import StorageManager
from AnnieXMedia.core.git import git
from AnnieXMedia.core.userbot import Userbot
from AnnieXMedia.misc import dbb, heroku

from .logging import LOGGER

StorageManager()
git()
dbb()
heroku()

app = MusicBotClient()
userbot = Userbot()


from .platforms import YouTubeAPI
from .platforms.Telegram import TeleAPI


class _DisabledPlatform:
    async def valid(self, url):
        return False


class _DisabledCarbon:
    async def generate(self, *args, **kwargs):
        import config
        return config.PLAYLIST_IMG_URL


# Compatibility objects keep legacy imports safe; non-YouTube providers
# are disabled and never used to resolve or stream music.
Apple = Resso = SoundCloud = Spotify = _DisabledPlatform()
Carbon = _DisabledCarbon()
Telegram = TeleAPI()
YouTube = YouTubeAPI()
