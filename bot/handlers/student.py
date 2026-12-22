"""Чат ученика: подключение по приглашению, кнопка «Кабинет», приём данных кабинета.

Ученик видит только свои данные: бот узнаёт его по Telegram ID, который сохранился при
подключении по одноразовому приглашению. Все присланные данные проверяются заново.
"""

import logging
from datetime import datetime, timezone

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot import launch, repo, student as cabinet
from bot.access import StudentOnly
from bot.db import tx
from bot.texts import all_variants, t

log = logging.getLogger("student")
router = Router(name="student")


async def send_cabinet(message: Message, con, conf, student) -> None:
    lang = cabinet.lang_of(student)
    first = student["full_name"].split()[0]
    if launch.api_mode(conf):
        text = t("hello_name", lang, name=first)
        if not repo.active_student_groups(con, student["id"]):
            text += "\n\n" + t("student_no_groups", lang)
        if lang == "uz":
            await launch.set_menu(message.bot, conf, message.chat.id, "uz")
        return await launch.send_open(message, conf, lang, text)
    text = t("student_hello", lang, name=first)
    if not repo.active_student_groups(con, student["id"]):
        text += "\n\n" + t("student_no_groups", lang)
    await message.answer(text, reply_markup=cabinet.keyboard(con, conf, student))


@router.message(CommandStart(deep_link=True, magic=F.args.startswith("s_")))
async def link(message: Message, command: CommandObject, bot: Bot, con, conf, state: FSMContext,
               student=None) -> None:
    """Ссылка-приглашение. Владельца, менеджера и учителей сюда не пускают их собственные /start выше."""
    await state.clear()
    code = command.args[2:][:40]
    with tx(con):
        status, row = repo.link_student(con, code, message.from_user.id)
    lang = cabinet.lang_of(row) if row is not None else (cabinet.lang_of(student) if student else "ru")
    if status == "ok":
        log.info("Ученик %s подключил кабинет", row["id"])
        await message.answer(t("student_linked", lang, name=row["full_name"]))
        for admin in repo.admin_ids(con, conf):
            try:
                await bot.send_message(admin, f"ℹ️ Ученик {row['full_name']} подключил кабинет в боте.")
            except TelegramAPIError:
                pass
        return await send_cabinet(message, con, conf, row)
    if status == "taken":
        await message.answer(t("link_taken", lang, name=row["full_name"]))
        return await send_cabinet(message, con, conf, row)
    if student is not None:
        await message.answer(t("link_bad", lang))
        return await send_cabinet(message, con, conf, student)
    key = "link_off" if status == "off" else "link_bad"
    await message.answer(t(key, "ru") + "\n\n" + t(key, "uz"))


@router.message(CommandStart(), StudentOnly())
@router.message(F.text.in_(all_variants("btn_refresh")), StudentOnly())
async def start(message: Message, state: FSMContext, con, conf, student) -> None:
    await state.clear()
    await send_cabinet(message, con, conf, student)


@router.message(F.web_app_data, StudentOnly())
async def cabinet_data(message: Message, con, conf, student) -> None:
    now = datetime.now(timezone.utc)
    saved = cabinet.process(con, student, message.from_user.id, message.web_app_data.data, message.date, now)
    log.info("Кабинет ученика %s: %s", student["id"], "сохранено" if saved.ok else "отклонено")
    await message.answer(saved.text, reply_markup=cabinet.keyboard(con, conf, repo.student(con, student["id"])))


@router.message(StudentOnly())
async def fallback(message: Message, student) -> None:
    await message.answer(t("student_press", cabinet.lang_of(student)))
