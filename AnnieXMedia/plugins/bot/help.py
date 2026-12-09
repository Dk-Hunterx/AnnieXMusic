from pyrogram import filters
from pyrogram.types import Message

from AnnieXMedia import app
from config import BANNED_USERS


HELP_TEXT = """**🎵 Music Commands**

**Everyone**
/play - Play audio in this group's voice chat
/vplay - Play video in this group's voice chat
/cplay - Play audio in the linked channel
/cvplay - Play video in the linked channel
/next - Skip to the next track
/stop - Stop playback
/seek SECONDS - Move forward in the current track
/speed - Change playback speed

**Group admins and authorized users**
/playforce - Force-play audio
/vplayforce - Force-play video
/cplayforce - Force-play audio in the linked channel
/cvplayforce - Force-play video in the linked channel

**Group admins**
/auth - Authorize a user for force-play (reply to them)
/unauth - Revoke force-play authorization
/authlist - Show authorized users
/channelplay linked - Use the linked channel
/channelplay CHANNEL_ID - Set a channel
/channelplay disable - Disable linked-channel playback

**Sudo**
All music commands, plus:
/gban - Globally ban a user
/ungban - Remove a global ban
/gbanlist - Show globally banned users
"""


@app.on_message(filters.command("help") & ~BANNED_USERS)
async def help_command(client, message: Message):
    await message.reply_text(HELP_TEXT, disable_web_page_preview=True)

@app.on_callback_query(filters.regex("^open_help$") & ~BANNED_USERS)
async def open_help_callback(client, query):
    await query.answer()
    await query.message.reply_text(HELP_TEXT, disable_web_page_preview=True)
