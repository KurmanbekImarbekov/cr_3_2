from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from db import database as db
from src.keyboards import tasks_keyboard
from src.states import AddTask, DeleteTask, DoneTask

router = Router()


def format_tasks(rows) -> str:
    if not rows:
        return "У вас пока нет задач. Добавьте первую через /add"
    lines = ["📋 Ваши задачи:\n"]
    for r in rows:
        icon = "✅" if r["is_done"] else "⬜"
        lines.append(f"{icon} {r['num']}. {r['title']}")
    return "\n".join(lines)


# ---------- /start ----------
@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    name = message.from_user.first_name
    db.register_user(message.from_user.id, name)
    await message.answer(
        f"Привет, {name}! 👋\n"
        "Я помогу вести список личных задач.\n\n"
        "/add — добавить задачу\n"
        "/tasks — список задач\n"
        "/done — отметить выполненной\n"
        "/delete — удалить задачу\n"
        "/stats — статистика"
    )


# ---------- /add ----------
@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    db.register_user(message.from_user.id, message.from_user.first_name)
    await state.set_state(AddTask.title)
    await message.answer("Введите название задачи:")


@router.message(AddTask.title, F.text, ~F.text.startswith("/"))
async def add_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if not title:
        await message.answer("Название не может быть пустым. Попробуйте ещё раз:")
        return
    db.add_task(message.from_user.id, title)
    await state.clear()
    await message.answer(f"✅ Задача добавлена: {title}")


# ---------- /tasks ----------
@router.message(Command("tasks"))
async def cmd_tasks(message: Message, state: FSMContext):
    await state.clear()
    rows = db.get_tasks(message.from_user.id)
    await message.answer(format_tasks(rows), reply_markup=tasks_keyboard(rows))


# ---------- /done ----------
@router.message(Command("done"))
async def cmd_done(message: Message, state: FSMContext):
    await state.set_state(DoneTask.number)
    await message.answer("Введите номер задачи, которую нужно отметить выполненной:")


@router.message(DoneTask.number, F.text, ~F.text.startswith("/"))
async def done_number(message: Message, state: FSMContext):
    if not message.text.strip().isdigit():
        await message.answer("❌ Нужно ввести число. Попробуйте ещё раз:")
        return
    num = int(message.text.strip())
    # запрос ищет только среди задач ЭТОГО пользователя —
    # чужая или несуществующая задача не найдётся
    if db.mark_done(message.from_user.id, num):
        await message.answer(f"🎉 Задача №{num} выполнена!")
    else:
        await message.answer(
            f"❌ Задача №{num} не найдена или принадлежит другому пользователю."
        )
    await state.clear()


# ---------- /delete ----------
@router.message(Command("delete"))
async def cmd_delete(message: Message, state: FSMContext):
    await state.set_state(DeleteTask.number)
    await message.answer("Введите номер задачи, которую нужно удалить:")


@router.message(DeleteTask.number, F.text, ~F.text.startswith("/"))
async def delete_number(message: Message, state: FSMContext):
    if not message.text.strip().isdigit():
        await message.answer("❌ Нужно ввести число. Попробуйте ещё раз:")
        return
    num = int(message.text.strip())
    if db.delete_task(message.from_user.id, num):
        await message.answer(f"🗑 Задача №{num} удалена.")
    else:
        await message.answer(
            f"❌ Задача №{num} не найдена или принадлежит другому пользователю."
        )
    await state.clear()


# ---------- /stats ----------
@router.message(Command("stats"))
async def cmd_stats(message: Message, state: FSMContext):
    await state.clear()
    s = db.get_stats(message.from_user.id)
    await message.answer(
        "📊 Статистика:\n"
        f"Всего задач: {s['total']}\n"
        f"✅ Выполнено: {s['done']}\n"
        f"⬜ Не выполнено: {s['not_done']}"
    )


# ---------- inline-кнопки из /tasks ----------
async def _refresh(call: CallbackQuery):
    rows = db.get_tasks(call.from_user.id)
    await call.message.edit_text(format_tasks(rows), reply_markup=tasks_keyboard(rows))


@router.callback_query(F.data.startswith("done:"))
async def cb_done(call: CallbackQuery):
    num = int(call.data.split(":")[1])
    if not db.mark_done(call.from_user.id, num):
        await call.answer("❌ Задача не найдена", show_alert=True)
        return
    await call.answer(f"Задача №{num} выполнена ✅")
    await _refresh(call)


@router.callback_query(F.data.startswith("del:"))
async def cb_delete(call: CallbackQuery):
    num = int(call.data.split(":")[1])
    if not db.delete_task(call.from_user.id, num):
        await call.answer("❌ Задача не найдена", show_alert=True)
        return
    await call.answer(f"Задача №{num} удалена 🗑")
    await _refresh(call)
