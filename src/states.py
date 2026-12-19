from aiogram.fsm.state import State, StatesGroup


class AddTask(StatesGroup):
    title = State()


class DoneTask(StatesGroup):
    number = State()


class DeleteTask(StatesGroup):
    number = State()
