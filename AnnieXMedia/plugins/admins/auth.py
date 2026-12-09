# Group-scoped force-play authorization
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import Message

from AnnieXMedia import app
from AnnieXMedia.misc import SUDOERS
from AnnieXMedia.utils import extract_user, int_to_alpha
from AnnieXMedia.utils.database import (
    delete_authuser,
    get_authuser,
    get_authuser_names,
    save_authuser,
)
from config import BANNED_USERS


async def _is_group_admin(chat_id: int, user_id: int) -> bool:
    if user_id in SUDOERS:
        return True
    try:
        member = await app.get_chat_member(chat_id, user_id)
        return member.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR)
    except Exception:
        return False


@app.on_message(filters.command("auth") & filters.group & ~BANNED_USERS)
async def auth(client, message: Message):
    if not await _is_group_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("Only group admins can authorize users.")
    if not message.reply_to_message and len(message.command) != 2:
        return await message.reply_text("Reply to a user or use /auth USER_ID.")
    try:
        user = await extract_user(message)
    except Exception:
        return await message.reply_text("User not found. Reply to their message or provide a valid ID.")
    token = await int_to_alpha(user.id)
    current = await get_authuser_names(message.chat.id) or []
    if token in current:
        return await message.reply_text(f"{user.mention} is already authorized in this group.")
    if len(current) >= 25:
        return await message.reply_text("This group has reached the 25-user authorization limit.")
    await save_authuser(message.chat.id, token, {
        "auth_user_id": user.id,
        "auth_name": user.first_name,
        "admin_id": message.from_user.id,
        "admin_name": message.from_user.first_name,
    })
    await message.reply_text(f"{user.mention} can now use force-play in this group.")


@app.on_message(filters.command("unauth") & filters.group & ~BANNED_USERS)
async def unauth(client, message: Message):
    if not await _is_group_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("Only group admins can revoke authorization.")
    if not message.reply_to_message and len(message.command) != 2:
        return await message.reply_text("Reply to a user or use /unauth USER_ID.")
    try:
        user = await extract_user(message)
    except Exception:
        return await message.reply_text("User not found.")
    token = await int_to_alpha(user.id)
    deleted = await delete_authuser(message.chat.id, token)
    if deleted:
        return await message.reply_text(f"{user.mention} is no longer authorized in this group.")
    return await message.reply_text(f"{user.mention} was not authorized in this group.")


@app.on_message(filters.command(["authlist", "authusers"]) & filters.group & ~BANNED_USERS)
async def authlist(client, message: Message):
    if not await _is_group_admin(message.chat.id, message.from_user.id):
        return await message.reply_text("Only group admins can view this list.")
    tokens = await get_authuser_names(message.chat.id) or []
    if not tokens:
        return await message.reply_text("No users are authorized in this group.")
    lines = ["**Authorized force-play users:**"]
    for token in tokens:
        record = await get_authuser(message.chat.id, token)
        if record:
            lines.append(f"• {record.get('auth_name', 'User')} — `{record.get('auth_user_id')}`")
    await message.reply_text("\n".join(lines))
