from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext


from src.keyboards import inline_buttons


router = Router()
users_data = {}

class Registration(StatesGroup):
    name = State()
    age = State()
    confirm = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.full_name}!"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        f"/start -  приветствие по имени\n"
        f"/help - список доступных команд\n"
        f"/register - пошаговая регитрация\n"
        f"/profile - просмотр профиля"
    )


@router.message(Command("register"))       
async def cmd_register(message: Message, state: FSMContext):
    await state.set_state(Registration.name)
    await message.answer("Шаг 1: Введите ваше имя:")


@router.message(Registration.name)       
async def wait_name(message: Message, state: FSMContext):
    name = (message.text).strip()

    if not name:
        await message.answer("Введите ваше имя:")
        return

    await state.update_data(name=name)
    await state.set_state(Registration.age)
    await message.answer(
        f"Шаг 2: Введите ваш возраст:"
    )


@router.message(Registration.age)       
async def wait_age(message: Message, state: FSMContext):

    try:
        age = int((message.text or "").strip())

    except ValueError:
        await message.answer(
            f"Это не число! Пожалуйста, введите возраст цифрами:"
        )
        return

    if age <= 0:
        await message.answer("Возраст не может быть равен 0 или быть отрицательным (число должно быть больше нуля)")
        return

    await state.update_data(age=age)
    await state.set_state(Registration.confirm)
    data = await state.get_data()
    await message.answer(
        f"Имя — {data['name']}\n"
        f"Возраст — {data['age']}",
        reply_markup=inline_buttons
    )


@router.callback_query(F.data == "confirm_reg")
async def confirm(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if "name" not in data or "age" not in data:
        await callback.answer("Сначала пройдите регистрацию!", show_alert=True)
        return

    users_data[callback.from_user.id] = data
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Регистрация завершена!")
    await callback.answer()


@router.callback_query(F.data == "restart_reg")
async def restart(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(Registration.name)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Начнем заново. Шаг 1: Введите ваше имя:")
    await callback.answer()


@router.message(Command("profile"))
async def profile(message: Message):
    user = users_data.get(message.from_user.id)
    if user:
        await message.answer(
            f"Ваши данные:\n"
            f"Имя — {user['name']}\n"
            f"Возраст — {user['age']}"
        )
    else:
        await message.answer(
            f"Вы не зарегистрированы. Напишите /register, чтобы пройти регистрацию."
        )