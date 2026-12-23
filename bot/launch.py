"""Как открыть приложение: кнопка «Приложение» рядом со строкой ввода и одно сообщение на /start.

На /start бот присылает одно сообщение: приветствие и большую синюю кнопку
«Зайти в мини-приложение»; руководителю (владелец, менеджер) — ещё кнопку «Настроить роли»
(приложение сразу открывается на экране «Люди»: кто учитель, кто менеджер). Никаких меню из
кнопок в чате нет: всё делается в приложении, оно не закрывается после сохранения.

Адрес связи (туннеля) меняется при каждом запуске бота. Чтобы кнопка в сообщении не устаревала,
бот помнит последнее такое сообщение в каждом чате (настройка open_msg:<чат>) и при новом адресе
сам меняет в нём кнопку. При новом /start прежнее сообщение удаляется — в чате одно приветствие.

Если связь с ботом (туннель) не запустилась — запасной режим: одна кнопка под строкой ввода
(у учителя — по кнопке на группу), приложение закрывается после сохранения, как в версии 3.0.
"""

import asyncio
import logging

from aiogram.exceptions import TelegramAPIError
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup, MenuButtonCommands, MenuButtonWebApp,
                           ReplyKeyboardRemove, WebAppInfo)

from bot import repo, webapi
from bot.texts import t

log = logging.getLogger("launch")


def api_mode(conf) -> bool:
    return bool(getattr(conf, "app_url", None))


def open_markup(conf, lang: str, admin: bool = False) -> InlineKeyboardMarkup | None:
    """Большая синяя кнопка «Зайти в мини-приложение» (+ «Настроить роли» для руководителя)."""
    if not api_mode(conf):
        return None
    rows = [[InlineKeyboardButton(text=t("btn_enter_app", lang), style="primary", web_app=WebAppInfo(url=conf.app_url))]]
    if admin:
        rows.append([InlineKeyboardButton(text=t("btn_roles", lang), web_app=WebAppInfo(url=conf.app_url + "&open=roles"))])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def clear_keyboard(message) -> None:
    """Убирает старые кнопки под строкой ввода: служебное сообщение сразу удаляется."""
    try:
        note = await message.answer("…", reply_markup=ReplyKeyboardRemove())
        await note.delete()
    except (TelegramAPIError, AttributeError):
        pass


OPEN_KEY = "open_msg:"
_tasks: set = set()      # фоновые обновления кнопок (ссылка нужна, чтобы задачу не убрал сборщик мусора)


def _chat_id(message) -> int | None:
    chat = getattr(message, "chat", None)
    return getattr(chat, "id", chat)


async def send_open(message, conf, lang: str, hello: str, admin: bool = False, classic=None, con=None) -> None:
    """Одно сообщение на /start: приветствие и кнопка приложения.

    classic — кнопки под строкой ввода для запасного режима (без туннеля).
    con — база: запомнить сообщение (чтобы обновлять в нём кнопку) и убрать прежнее.
    """
    if api_mode(conf):
        await clear_keyboard(message)
        chat_id = _chat_id(message)
        old = repo.get_setting(con, OPEN_KEY + str(chat_id)) if con is not None and chat_id else ""
        sent = await message.answer(hello + "\n\n" + t("open_app_hint", lang), reply_markup=open_markup(conf, lang, admin))
        if con is not None and chat_id and getattr(sent, "message_id", None):
            repo.set_setting(con, 0, OPEN_KEY + str(chat_id), f"{sent.message_id}:{lang}:{1 if admin else 0}", quiet=True)
            if old:
                try:
                    await message.bot.delete_message(chat_id, int(old.split(":")[0]))
                except (TelegramAPIError, ValueError, AttributeError):
                    pass          # старше 48 часов или уже удалено — не страшно
        return
    await message.answer(hello + "\n\n" + t("classic_hint", lang), reply_markup=classic)


async def set_menu(bot, conf, chat_id: int | None = None, lang: str = "ru") -> None:
    """Кнопка меню бота: приложение (или обычный список команд, если туннеля нет)."""
    try:
        if api_mode(conf):
            button = MenuButtonWebApp(text=t("menu_app", lang), web_app=WebAppInfo(url=conf.app_url))
        else:
            button = MenuButtonCommands()
        await bot.set_chat_menu_button(chat_id=chat_id, menu_button=button)
    except TelegramAPIError as e:
        log.warning("Кнопка меню не обновлена: %s", type(e).__name__)


async def refresh_buttons(bot, con, conf) -> int:
    """Новый адрес связи: поменять кнопку в запомненных сообщениях «Зайти в мини-приложение»."""
    done = 0
    rows = con.execute("SELECT key, value FROM settings WHERE key LIKE ?", (OPEN_KEY + "%",)).fetchall()
    for row in rows:
        if not api_mode(conf):
            break
        try:
            chat_id = int(row["key"][len(OPEN_KEY):])
            msg_id, lang, admin = row["value"].split(":")
            await bot.edit_message_reply_markup(chat_id=chat_id, message_id=int(msg_id),
                                                reply_markup=open_markup(conf, lang, admin == "1"))
            done += 1
        except ValueError:
            con.execute("DELETE FROM settings WHERE key = ?", (row["key"],))
        except TelegramAPIError as e:
            if "not modified" in str(e):
                done += 1
            elif "not found" in str(e) or "can't be edited" in str(e):
                con.execute("DELETE FROM settings WHERE key = ?", (row["key"],))
            else:
                log.info("Кнопка в чате %s не обновлена: %s", row["key"], type(e).__name__)
        await asyncio.sleep(0.1)
    if rows:
        log.info("Кнопки приложения обновлены: %s из %s", done, len(rows))
    return done


async def run_api(bot, con, conf, notify_owner) -> None:
    """Запускает API и туннель; следит за туннелем и при сбое перезапускает его."""
    from bot.tunnel import Tunnel

    if conf.api_mode == "off":
        log.info("Приложение с API выключено (config.ini: [api] mode = off) — кнопки в чате")
        return
    try:
        runner = await webapi.start(con, conf, bot)
    except OSError as e:
        log.warning("Порт %s занят или недоступен: %s", conf.api_port, e)
        await notify_owner(f"⚠️ Приложение работает в режиме кнопок: порт {conf.api_port} занят. "
                           "Поменяйте [api] port в config.ini и перезапустите бота.")
        return
    tunnel = None
    warned = False
    fails = 0                     # неудачи подряд: пауза растёт до 10 минут (Cloudflare не любит частых запросов)
    try:
        while True:
            if conf.api_public_url:
                url = conf.api_public_url
            else:
                if tunnel is None or not tunnel.alive():
                    if tunnel is not None:
                        await tunnel.stop()
                    tunnel = Tunnel(conf.api_port)
                    url = await tunnel.start()
                else:
                    url = conf.api_url
            if url:
                if url != conf.api_url:
                    conf.api_url, conf.app_url = url, webapi.app_url(conf, url)
                    await set_menu(bot, conf)
                    log.info("Приложение: %s", conf.app_url)
                    _tasks.add(task := asyncio.create_task(refresh_buttons(bot, con, conf)))
                    task.add_done_callback(_tasks.discard)
                    if warned:
                        await notify_owner("✅ Связь приложения с ботом снова работает. Нажмите /start — "
                                           "запасные кнопки исчезнут, приложение снова не будет закрываться.")
                warned = False
                fails = 0
            else:
                fails += 1
            if not url and not warned:
                warned = True
                conf.api_url = conf.app_url = None
                await set_menu(bot, conf)
                from bot.tunnel import executable
                if executable() is None:
                    hint = ("Нет файла tools\\cloudflared.exe. Закройте окно бота и запустите update.bat ещё раз — "
                            "новая версия update.bat скачает cloudflared (программа Cloudflare, в Windows не устанавливается).")
                else:
                    why = getattr(tunnel, "why", "") if tunnel is not None else ""
                    hint = ((f"Причина: {why}. " if why else "") + "Бот пробует снова: сначала каждую минуту, потом реже (до 10 минут); подробности — "
                            "в файле data\\cloudflared.log в папке бота.")
                await notify_owner("⚠️ Связь приложения с ботом (туннель Cloudflare) не запустилась. Пока работает "
                                   "запасной режим: нажмите /start — под строкой ввода будет кнопка «Зайти в "
                                   "мини-приложение»; приложение будет закрываться после сохранения. " + hint)
            await asyncio.sleep(60 if fails <= 1 else min(600, 60 * 2 ** (fails - 1)))
    finally:
        if tunnel is not None:
            await tunnel.stop()
        await runner.cleanup()
