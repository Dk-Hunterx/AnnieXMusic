import asyncio

from pyrogram import filters
from pyrogram.errors import FloodWait

from AnnieXMedia import app
from AnnieXMedia.misc import SUDOERS
from AnnieXMedia.utils.database import (
    add_broadcast_channel,
    get_broadcast_channels,
    get_served_chats,
    get_served_users,
    remove_broadcast_channel,
)

IS_BROADCASTING = False


async def _send_to(target, source_message, text, pin_mode):
    while True:
        try:
            if source_message:
                sent = await app.copy_message(
                    chat_id=target,
                    from_chat_id=source_message.chat.id,
                    message_id=source_message.id,
                )
            else:
                sent = await app.send_message(target, text)
            if pin_mode:
                try:
                    await sent.pin(disable_notification=(pin_mode == "silent"))
                except Exception:
                    pass
            return True
        except FloodWait as wait:
            if int(wait.value) > 300:
                return False
            await asyncio.sleep(int(wait.value) + 1)
        except Exception:
            return False


async def _broadcast(message, text, include_users, include_channels, pin_mode):
    global IS_BROADCASTING
    if IS_BROADCASTING:
        return await message.reply_text("A broadcast is already running.")
    IS_BROADCASTING = True
    status = await message.reply_text("Broadcast started. Please wait...")
    counts = {"groups": [0, 0], "users": [0, 0], "channels": [0, 0]}
    try:
        for item in await get_served_chats():
            target = int(item["chat_id"])
            counts["groups"][1] += 1
            if await _send_to(target, message.reply_to_message, text, pin_mode):
                counts["groups"][0] += 1
            await asyncio.sleep(0.15)

        if include_users:
            for item in await get_served_users():
                target = int(item["user_id"])
                counts["users"][1] += 1
                if await _send_to(target, message.reply_to_message, text, None):
                    counts["users"][0] += 1
                await asyncio.sleep(0.15)

        if include_channels:
            for item in await get_broadcast_channels():
                target = int(item["chat_id"])
                counts["channels"][1] += 1
                if await _send_to(target, message.reply_to_message, text, pin_mode):
                    counts["channels"][0] += 1
                else:
                    try:
                        member = await app.get_chat_member(target, app.id)
                        if str(member.status).lower().endswith("left"):
                            await remove_broadcast_channel(target)
                    except Exception:
                        await remove_broadcast_channel(target)
                await asyncio.sleep(0.15)

        g, u, ch = counts["groups"], counts["users"], counts["channels"]
        successful = g[0] + u[0] + ch[0]
        attempted = g[1] + u[1] + ch[1]
        await status.edit_text(
            "Broadcast finished.\n\n"
            f"Groups: {g[0]}/{g[1]}\n"
            f"Users: {u[0]}/{u[1]}\n"
            f"Channels: {ch[0]}/{ch[1]}\n"
            f"Successful: {successful}\nFailed: {attempted - successful}"
        )
    finally:
        IS_BROADCASTING = False


@app.on_message(filters.channel)
async def remember_broadcast_channel(client, message):
    try:
        member = await app.get_chat_member(message.chat.id, app.id)
        if str(member.status).lower().endswith("administrator"):
            await add_broadcast_channel(message.chat.id, message.chat.title or "")
    except Exception:
        pass


@app.on_message(filters.command("gcast") & SUDOERS)
async def group_broadcast(client, message):
    text = message.text.split(None, 1)[1].strip() if len(message.command) > 1 else None
    if not message.reply_to_message and not text:
        return await message.reply_text("Usage: reply to a message with /gcast or send /gcast <text>.")
    await _broadcast(message, text, False, False, None)


@app.on_message(filters.command("broadcast") & SUDOERS)
async def full_broadcast(client, message):
    raw = message.text.split(None, 1)[1].strip() if len(message.command) > 1 else ""
    pin_mode = "silent" if "-pin" in raw else None
    if "-pinloud" in raw:
        pin_mode = "loud"
    text = raw.replace("-pinloud", "").replace("-pin", "").strip()
    if not message.reply_to_message and not text:
        return await message.reply_text(
            "Usage: /broadcast <text> or reply to a message with /broadcast.\n"
            "Options: -pin, -pinloud"
        )
    await _broadcast(message, text, True, True, pin_mode)
