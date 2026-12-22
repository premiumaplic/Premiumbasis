"""Как открыть приложение: кнопка «Приложение» рядом со строкой ввода и кнопка под сообщением.

Когда туннель работает (conf.app_url задан), чат почти пустой: бот здороваться и даёт одну
кнопку. Все действия — в приложении, оно не закрывается после сохранения. Старые кнопки под
строкой ввода убираются. Если туннель не работает — бот показывает прежние кнопки в чате.
"""

import asyncio
import logging

from aiogram.exceptions import TelegramAPIError
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup, MenuButtonCommands, MenuButtonWebApp,
                           ReplyKeyboardRemove, WebAppInfo)

from bot import webapi
from bot.texts import t

log = logging.getLogger("launch")


def api_mode(conf) -> bool:
    return bool(getattr(conf, "app_url", None))


def open_markup(conf, lang: str) -> InlineKeyboardMarkup | None:
    if not api_mode(conf):
        return None
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
        text=t("btn_open_app", lang), web_app=WebAppInfo(url=conf.app_url))]])


async def send_open(message, conf, lang: str, hello: str) -> None:
    """Приветствие без кнопок под строкой ввода и одна кнопка «Открыть приложение»."""
    await message.answer(hello + "\n\n" + t("open_app_hint", lang), reply_markup=ReplyKeyboardRemove())
    await message.answer(t("btn_open_app", lang) + ":", reply_markup=open_markup(conf, lang))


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
                warned = False
            elif not warned:
                warned = True
                conf.api_url = conf.app_url = None
                await set_menu(bot, conf)
                from bot.tunnel import executable
                if executable() is None:
                    hint = ("Нет файла tools\\cloudflared.exe. Закройте окно бота и запустите update.bat ещё раз — "
                            "новая версия update.bat скачает cloudflared (программа Cloudflare, в Windows не устанавливается).")
                else:
                    hint = "Проверьте интернет. Бот пробует снова каждую минуту."
                await notify_owner("⚠️ Связь приложения с ботом (туннель Cloudflare) не запустилась — пока работают "
                                   "прежние кнопки в чате. " + hint)
            await asyncio.sleep(60)
    finally:
        if tunnel is not None:
            await tunnel.stop()
        await runner.cleanup()
