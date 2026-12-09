# Authored By Certified Coders © 2025
from pyrogram.types import InlineKeyboardButton

import config
from AnnieXMedia import app


def start_panel(_):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["S_B_1"], url=f"https://t.me/{app.username}?startgroup=true"
            ),
            InlineKeyboardButton(text=_["S_B_2"], url=config.SUPPORT_CHANNEL),
        ],
    ]
    return buttons


def private_panel(_):
    return [
        [
            InlineKeyboardButton(
                text="➕ Add me to your group",
                url=f"https://t.me/{app.username}?startgroup=true",
            )
        ],
        [
            InlineKeyboardButton(text="Help", callback_data="open_help"),
        ],
        [
            InlineKeyboardButton(
                text="Support",
                url="https://t.me/+PJFhQTIsbdY3YjU1",
            ),
            InlineKeyboardButton(
                text="Update",
                url="https://t.me/+sEv0qBVqxjc0NDhl",
            ),
        ],
        [
            InlineKeyboardButton(
                text="Owner",
                url="https://t.me/Massom_Bacha",
            ),
        ],
    ]
