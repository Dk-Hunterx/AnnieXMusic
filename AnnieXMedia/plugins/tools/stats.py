import platform
from sys import version as pyver

import psutil
from pyrogram import __version__ as pyrover
from pyrogram import filters
from pyrogram.errors import MessageIdInvalid
from pyrogram.types import InputMediaVideo, Message
from pytgcalls.__version__ import __version__ as pytgver

import config
from AnnieXMedia import app
from AnnieXMedia.core.userbot import assistants
from AnnieXMedia.misc import SUDOERS, mongodb
from AnnieXMedia.plugins import ALL_MODULES
from AnnieXMedia.utils.database import (
    get_broadcast_channels,
    get_banned_users,
    get_gbanned,
    get_served_chats,
    get_served_users,
    get_sudoers,
)
from AnnieXMedia.utils.decorators.language import language, languageCB
from AnnieXMedia.utils.inline.stats import (
    build_stats_keyboard,
    build_back_keyboard,
    StatsCallbacks,
)
from config import BANNED_USERS


async def _edit_media_or_reply_with_video(cbq, caption: str, reply_markup):
    media = InputMediaVideo(media=config.STATS_VID_URL, caption=caption)
    try:
        await cbq.edit_message_media(media=media, reply_markup=reply_markup)
    except MessageIdInvalid:
        await cbq.message.reply_video(
            video=config.STATS_VID_URL, caption=caption, reply_markup=reply_markup
        )


@app.on_message(filters.command(["stats", "gstats"]) & ~BANNED_USERS)
@language
async def open_stats(client, message: Message, _):
    is_sudo = bool(message.from_user and message.from_user.id in SUDOERS)
    keyboard = build_stats_keyboard(_, is_sudo)
    await message.reply_video(
        video=config.STATS_VID_URL,
        caption=_[ "gstats_2" ].format(app.mention),
        reply_markup=keyboard,
    )


@app.on_callback_query(filters.regex(f"^{StatsCallbacks.BACK}$") & ~BANNED_USERS)
@languageCB
async def handle_back_to_stats(client, callback_query, _):
    is_sudo = callback_query.from_user.id in SUDOERS
    keyboard = build_stats_keyboard(_, is_sudo)
    await callback_query.edit_message_text(
        text=_[ "gstats_2" ].format(app.mention), reply_markup=keyboard
    )


@app.on_callback_query(filters.regex(f"^{StatsCallbacks.SHOW_OVERVIEW}$") & ~BANNED_USERS)
@languageCB
async def handle_show_overview(client, callback_query, _):
    await callback_query.answer()
    back_keyboard = build_back_keyboard(_)
    await callback_query.edit_message_text(_["gstats_1"].format(app.mention))
    groups = len(await get_served_chats())
    users = len(await get_served_users())
    channels = len(await get_broadcast_channels())
    banned = len(set(await get_banned_users()) | set(await get_gbanned()))
    sudo_count = len(await get_sudoers())
    caption = (
        f"<b>{app.mention} statistics</b>\n\n"
        f"<b>Assistants:</b> <code>{len(assistants)}</code>\n"
        f"<b>Groups:</b> <code>{groups}</code>\n"
        f"<b>Users:</b> <code>{users}</code>\n"
        f"<b>Channels:</b> <code>{channels}</code>\n"
        f"<b>Blocked users:</b> <code>{len(BANNED_USERS)}</code>\n"
        f"<b>Loaded modules:</b> <code>{len(ALL_MODULES)}</code>\n"
        f"<b>Sudo users:</b> <code>{len(SUDOERS)}</code>\n"
        f"<b>Auto-leave assistants:</b> <code>{config.AUTO_LEAVING_ASSISTANT}</code>\n"
        f"<b>Play duration limit:</b> <code>{config.DURATION_LIMIT_MIN} minutes</code>"
    )
    await _edit_media_or_reply_with_video(callback_query, caption, back_keyboard)


@app.on_callback_query(filters.regex(f"^{StatsCallbacks.SHOW_BOT_STATS}$") & ~BANNED_USERS)
@languageCB
async def handle_show_bot_stats(client, callback_query, _):
    if callback_query.from_user.id not in SUDOERS:
        return await callback_query.answer(_["gstats_4"], show_alert=True)
    back_keyboard = build_back_keyboard(_)
    await callback_query.answer()
    await callback_query.edit_message_text(_["gstats_1"].format(app.mention))

    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    try:
        freq = psutil.cpu_freq()
        cpu_freq = f"{freq.current:.0f} MHz" if freq else "Unavailable"
    except Exception:
        cpu_freq = "Unavailable"
    db_stats = await mongodb.command("dbstats")
    groups = len(await get_served_chats())
    users = len(await get_served_users())
    channels = len(await get_broadcast_channels())
    banned = len(set(await get_banned_users()) | set(await get_gbanned()))
    sudo_count = len(await get_sudoers())
    caption = (
        f"<b>{app.mention} system statistics</b>\n\n"
        f"<b>Modules:</b> <code>{len(ALL_MODULES)}</code>\n"
        f"<b>Platform:</b> <code>{platform.system()}</code>\n"
        f"<b>RAM total / used:</b> <code>{memory.total / 1024**3:.2f} / {memory.used / 1024**3:.2f} GiB</code>\n"
        f"<b>CPU cores:</b> <code>{psutil.cpu_count(logical=False)} physical / {psutil.cpu_count(logical=True)} logical</code>\n"
        f"<b>CPU frequency:</b> <code>{cpu_freq}</code>\n"
        f"<b>Python:</b> <code>{pyver.split()[0]}</code>\n"
        f"<b>Pyrogram:</b> <code>{pyrover}</code>\n"
        f"<b>PyTgCalls:</b> <code>{pytgver}</code>\n"
        f"<b>Disk total / used / free:</b> <code>{disk.total / 1024**3:.2f} / {disk.used / 1024**3:.2f} / {disk.free / 1024**3:.2f} GiB</code>\n\n"
        f"<b>Groups:</b> <code>{groups}</code>\n"
        f"<b>Users:</b> <code>{users}</code>\n"
        f"<b>Channels:</b> <code>{channels}</code>\n"
        f"<b>Blocked users:</b> <code>{len(BANNED_USERS)}</code>\n"
        f"<b>Sudo users:</b> <code>{len(await get_sudoers())}</code>\n\n"
        f"<b>DB data size:</b> <code>{db_stats['dataSize'] / 1024**2:.2f} MB</code>\n"
        f"<b>DB storage:</b> <code>{db_stats['storageSize'] / 1024**2:.2f} MB</code>\n"
        f"<b>DB collections:</b> <code>{db_stats['collections']}</code>\n"
        f"<b>DB documents:</b> <code>{db_stats['objects']}</code>"
    )
    await _edit_media_or_reply_with_video(callback_query, caption, back_keyboard)
