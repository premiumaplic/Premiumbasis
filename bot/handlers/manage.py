"""Руководитель: изменения из раздела «Ученики центра» и назначение менеджера.

Менеджер центра один. Он работает с панелью, меню и учениками наравне с владельцем;
назначить или снять менеджера может только владелец.
"""

import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot import manage, panel, repo, reports, schedule
from bot.access import OwnerOnly, RealOwnerOnly
from bot.db import tx
from bot.handlers.common import show
from bot.texts import t
from bot.ui import A, kb

log = logging.getLogger("manage")
router = Router(name="manage")
router.message.filter(OwnerOnly())
router.callback_query.filter(OwnerOnly())


class StudentsOps(Filter):
    async def __call__(self, message: Message) -> bool:
        return bool(message.web_app_data) and manage.is_ops(message.web_app_data.data)


async def send_invites(message: Message, con, invites) -> None:
    for name, code in invites:
        await message.answer(t("invite_text", "ru", name=name, link=repo.invite_link(con, code)))


@router.message(F.web_app_data, StudentsOps())
async def students_ops(message: Message, con, conf, teacher=None) -> None:
    try:
        data = manage.parse(message.web_app_data.data)
        if reports.submission_seen(con, data["u"]):
            return await message.answer("Эти изменения уже сохранены.", reply_markup=panel.keyboard(con, conf, teacher))
        with tx(con):
            out = manage.apply(con, message.from_user.id, data, schedule.today())
            reports.record_submission(con, data["u"], message.from_user.id, "os", "saved")
    except manage.OpsError:
        return await message.answer("Изменения не сохранены: данные повреждены или устарели. "
                                    "Откройте «🎓 Ученики центра» заново.", reply_markup=panel.keyboard(con, conf, teacher))
    log.info("Ученики центра: изменений %s, пропущено %s", out.changed, len(out.skipped))
    lines = [f"Сохранено изменений: {out.changed}."] + out.lines[:40]
    if out.skipped:
        lines += ["", "Пропущено:"] + [f"• {x}" for x in out.skipped[:20]]
    await message.answer("\n".join(lines), reply_markup=panel.keyboard(con, conf, teacher))
    await send_invites(message, con, out.invites)


# ================================================================ менеджер центра

class SetManager(StatesGroup):
    tg_id = State()
    name = State()


def manager_text(con) -> str:
    mid = repo.manager_id(con)
    if not mid:
        return ("Менеджер центра не назначен.\n\n"
                "Менеджер работает с ботом наравне с вами: панель центра, ученики, учителя, группы, "
                "настройки, бэкапы. Назначить или снять менеджера можете только вы.")
    return (f"Менеджер центра: {repo.get_setting(con, 'manager_name') or '—'}\n"
            f"Telegram ID: {mid}\n\n"
            "Менеджер видит панель центра и «Ученики центра», меню владельца и получает те же уведомления.")


@router.callback_query(A.filter(F.act == "manager"), RealOwnerOnly())
async def manager_menu(cb: CallbackQuery, state: FSMContext, con) -> None:
    await state.clear()
    rows = [[("🧑‍💼 Назначить менеджера" if not repo.manager_id(con) else "🔁 Заменить менеджера",
              A(act="mgr_set"))]]
    if repo.manager_id(con):
        rows.append([("✖️ Снять менеджера", A(act="mgr_off"))])
    rows.append([("⬅️ Меню", A(act="menu"))])
    await show(cb, manager_text(con), kb(*rows))


@router.callback_query(A.filter(F.act == "mgr_set"), RealOwnerOnly())
async def manager_set(cb: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(SetManager.tg_id)
    await show(cb, "Пришлите Telegram ID менеджера (только цифры).\n"
                   "Узнать его просто: пусть менеджер напишет боту /myid.",
               kb([("⬅️ Назад", A(act="manager")), ("✖️ Отмена", A(act="cancel"))]))


@router.message(SetManager.tg_id, RealOwnerOnly())
async def manager_tg(message: Message, state: FSMContext, con, conf) -> None:
    text = (message.text or "").strip()
    if not text.isdigit() or len(text) < 5:
        return await message.answer("Нужен Telegram ID — только цифры, например 123456789.")
    tg_id = int(text)
    if tg_id == conf.owner_id:
        return await message.answer("Это ваш собственный ID. Пришлите ID менеджера.")
    if repo.teacher_by_tg(con, tg_id):
        return await message.answer("Этот человек уже учитель в боте. Менеджер — отдельный человек; "
                                    "пришлите другой ID или сначала отключите учителя.")
    if repo.student_by_tg(con, tg_id):
        return await message.answer("К этому Telegram подключён кабинет ученика. Пришлите другой ID.")
    await state.update_data(tg_id=tg_id)
    await state.set_state(SetManager.name)
    await message.answer("Как зовут менеджера? (имя и фамилия, до 60 знаков)")


@router.message(SetManager.name, RealOwnerOnly())
async def manager_name(message: Message, bot: Bot, state: FSMContext, con) -> None:
    name = " ".join((message.text or "").split())
    if not 2 <= len(name) <= 60:
        return await message.answer("Нужно имя от 2 до 60 знаков.")
    data = await state.get_data()
    await state.clear()
    repo.set_manager(con, message.from_user.id, data["tg_id"], name)
    log.info("Назначен менеджер центра")
    await message.answer(f"Готово: менеджер — {name}. Пусть он отправит боту /start.",
                         reply_markup=kb([("⬅️ Меню", A(act="menu"))]))
    try:
        await bot.send_message(data["tg_id"], f"Здравствуйте, {name}. Вас назначили менеджером учебного центра. "
                                              "Отправьте /start, чтобы открыть панель и меню.")
    except TelegramAPIError:
        await message.answer("Не смог написать менеджеру: пусть он сам откроет бота и нажмёт Start.")


@router.callback_query(A.filter(F.act == "mgr_off"), RealOwnerOnly())
async def manager_off(cb: CallbackQuery, state: FSMContext, con) -> None:
    repo.set_manager(con, cb.from_user.id, None)
    await cb.answer("Менеджер снят")
    await manager_menu(cb, state, con)
