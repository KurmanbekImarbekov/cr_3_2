from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def tasks_keyboard(rows) -> InlineKeyboardMarkup | None:
    """Кнопки «✅ N» для невыполненных задач и «🗑 N» для удаления."""
    builder = InlineKeyboardBuilder()
    for r in rows:
        if not r["is_done"]:
            builder.button(text=f"✅ {r['num']}", callback_data=f"done:{r['num']}")
    for r in rows:
        builder.button(text=f"🗑 {r['num']}", callback_data=f"del:{r['num']}")
    if not rows:
        return None
    builder.adjust(5)
    return builder.as_markup()
