"""Туннель Cloudflare: безопасный путь от приложения в Telegram к боту на этом компьютере.

Бот запускает tools/cloudflared.exe (лежит в папке бота, в Windows ничего не устанавливается):
    cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8787
Cloudflare выдаёт адрес вида https://слова-через-дефис.trycloudflare.com — бесплатно и без
регистрации. Соединение исходящее: на роутере и в Windows ничего открывать не нужно.
Адрес меняется при каждом запуске — бот сам вписывает новый адрес в кнопку «Приложение».

Как бот проверяет, что адрес работает (версия 3.3):
1. ждёт, пока cloudflared подключится к Cloudflare (строка «Registered tunnel connection»);
2. ещё DNS_PAUSE секунд не спрашивает адрес. Если спросить слишком рано, Windows и провайдер
   запоминают ответ «такого адреса нет» до 15–30 минут — и проверка не проходит, хотя адрес
   уже работает. В версиях до 3.3 бот спрашивал сразу, получал этот ответ, перезапускал туннель
   с новым адресом — и так по кругу (в окне бота: «Адрес туннеля не отвечает»);
3. открывает https://адрес/api/ping: через обычный DNS компьютера, а если он не помогает — через
   публичный DNS Cloudflare/Google по HTTPS (DoH), минуя память Windows;
4. если открыть так и не удалось, но Cloudflare адрес знает и туннель подключён, — адрес всё
   равно принимается: телефоны спрашивают DNS сами, память этого компьютера им не мешает.
Весь вывод cloudflared пишется в data/cloudflared.log — по нему видно, что пошло не так.

Если туннель не поднялся (нет файла, нет интернета, Cloudflare недоступен) — бот работает
в запасном режиме и сообщает об этом владельцу.
"""

import asyncio
import logging
import os
import re
import shutil
import socket
import sys
from pathlib import Path

import aiohttp
from aiohttp.abc import AbstractResolver

from bot.config import data_dir, root_dir

log = logging.getLogger("tunnel")
URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
START_TIMEOUT = 45      # секунд на получение адреса
REGISTER_TIMEOUT = 60   # секунд, пока cloudflared подключится к Cloudflare
DNS_PAUSE = 15          # секунд тишины перед первым запросом адреса (см. выше, п. 2)
READY_TIMEOUT = 75      # секунд, пока адрес начнёт отвечать
LOG_LIMIT = 2_000_000   # data/cloudflared.log больше 2 МБ — начинается заново
DOH = ("https://cloudflare-dns.com/dns-query", "https://1.1.1.1/dns-query", "https://dns.google/resolve")
REGISTERED = "Registered tunnel connection"


async def public_ips(host: str) -> list[str]:
    """Адреса имени по публичному DNS через HTTPS (DoH) — без памяти DNS этого компьютера."""
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
        for base in DOH:
            try:
                async with session.get(base, params={"name": host, "type": "A"},
                                       headers={"accept": "application/dns-json"}) as resp:
                    data = await resp.json(content_type=None)
                ips = [a["data"] for a in data.get("Answer", []) if a.get("type") == 1]
                if ips:
                    return ips
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError, KeyError, TypeError, AttributeError):
                continue
    return []


class _Pinned(AbstractResolver):
    """Для имени туннеля — адреса из публичного DNS, для остальных — обычный DNS."""

    def __init__(self, host: str, ips: list[str]):
        self.host, self.ips = host, ips
        self.default = aiohttp.ThreadedResolver()

    async def resolve(self, host, port=0, family=socket.AF_INET):
        if host == self.host:
            return [{"hostname": host, "host": ip, "port": port, "family": socket.AF_INET,
                     "proto": 0, "flags": socket.AI_NUMERICHOST} for ip in self.ips]
        return await self.default.resolve(host, port, family)

    async def close(self):
        await self.default.close()


def _why(e: BaseException) -> str:
    text = str(e) or type(e).__name__
    return text[:160]


def executable() -> Path | None:
    """cloudflared рядом с ботом (tools/), иначе — найденный в системе (для проверки на Linux)."""
    name = "cloudflared.exe" if sys.platform == "win32" else "cloudflared"
    for folder in (root_dir() / "tools", root_dir() / "app" / "tools"):
        path = folder / name
        if path.exists():
            return path
    found = shutil.which("cloudflared")
    return Path(found) if found else None


class Tunnel:
    def __init__(self, port: int):
        self.port = port
        self.proc: asyncio.subprocess.Process | None = None
        self.url: str | None = None
        self._drain: asyncio.Task | None = None
        self._registered = asyncio.Event()
        self._log = None
        self.why = ""                       # почему адрес не принят (для сообщения владельцу)

    def _open_log(self) -> None:
        path = data_dir() / "cloudflared.log"
        try:
            mode = "w" if path.exists() and path.stat().st_size > LOG_LIMIT else "a"
            self._log = open(path, mode, encoding="utf-8")
            self._log.write("\n===== запуск туннеля =====\n")
        except OSError:
            self._log = None

    def _note(self, text: str) -> None:
        if self._log:
            try:
                self._log.write(text + "\n")
                self._log.flush()
            except OSError:
                pass
        if REGISTERED in text:
            self._registered.set()

    async def start(self) -> str | None:
        exe = executable()
        if exe is None:
            log.warning("Нет tools/cloudflared.exe — приложение работает в режиме кнопок в чате")
            return None
        env = dict(os.environ)
        # cloudflared не должен ничего писать вне папки бота
        env["HOME"] = env["USERPROFILE"] = str(data_dir())
        try:
            self.proc = await asyncio.create_subprocess_exec(
                str(exe), "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{self.port}",
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT, env=env,
                **({"creationflags": 0x08000000} if sys.platform == "win32" else {}))   # без отдельного окна
        except OSError as e:
            log.warning("Не удалось запустить cloudflared: %s", e)
            self.why = "cloudflared не запустился"
            return None
        self._open_log()
        try:
            self.url = await asyncio.wait_for(self._find_url(), START_TIMEOUT)
        except asyncio.TimeoutError:
            log.warning("Cloudflare не выдал адрес за %s с (подробности — data/cloudflared.log)", START_TIMEOUT)
            self.why = "Cloudflare не выдал адрес"
            await self.stop()
            return None
        self._drain = asyncio.create_task(self._read_rest())
        log.info("Туннель: адрес %s, жду подключения к Cloudflare", self.url)
        try:
            await asyncio.wait_for(self._registered.wait(), REGISTER_TIMEOUT)
        except asyncio.TimeoutError:
            log.warning("cloudflared не подключился к Cloudflare за %s с (подробности — data/cloudflared.log)",
                        REGISTER_TIMEOUT)
            self.why = "cloudflared не подключился к Cloudflare (возможно, провайдер закрывает порт 7844)"
            await self.stop()
            return None
        await asyncio.sleep(DNS_PAUSE)          # не спрашивать DNS слишком рано (см. описание файла)
        ok, why = await self._wait_ready()
        if not ok:
            host = self.url.split("//", 1)[1]
            if self.alive() and await public_ips(host):
                log.warning("Туннель: этот компьютер не открыл адрес сам (%s), но Cloudflare его знает и туннель "
                            "подключён — адрес принят: %s", why, self.url)
                return self.url
            log.warning("Адрес туннеля не отвечает: %s (%s)", self.url, why)
            self.why = "адрес туннеля не отвечает: " + why
            await self.stop()
            return None
        log.info("Туннель готов: %s", self.url)
        return self.url

    async def _find_url(self) -> str:
        while True:
            line = await self.proc.stdout.readline()
            if not line:
                raise asyncio.TimeoutError
            text = line.decode("utf-8", "replace").rstrip()
            self._note(text)
            match = URL_RE.search(text)
            if match:
                return match.group(0)

    async def _read_rest(self) -> None:
        # вывод нужно читать, иначе процесс остановится, когда переполнится буфер
        while self.proc and self.proc.returncode is None:
            line = await self.proc.stdout.readline()
            if not line:
                break
            text = line.decode("utf-8", "replace").strip()
            self._note(text)
            if " ERR " in text:
                log.info("cloudflared: %s", text[-200:])

    async def _probe(self, session) -> str:
        """Пустая строка — адрес ответил; иначе — что помешало."""
        try:
            async with session.get(f"{self.url}/api/ping") as resp:
                return "" if resp.status == 200 else f"ответ {resp.status}"
        except asyncio.TimeoutError:
            return "нет ответа за 8 с"
        except aiohttp.ClientError as e:
            return _why(e)

    async def _wait_ready(self) -> tuple[bool, str]:
        """Открыть адрес/api/ping: через DNS компьютера, при неудаче — через публичный DNS."""
        loop = asyncio.get_running_loop()
        deadline = loop.time() + READY_TIMEOUT
        host = self.url.split("//", 1)[1]
        why, pinned = "", None
        timeout = aiohttp.ClientTimeout(total=8)
        try:
            async with aiohttp.ClientSession(timeout=timeout) as plain:
                while loop.time() < deadline:
                    why = await self._probe(plain)
                    if not why:
                        return True, ""
                    if pinned is None:
                        ips = await public_ips(host)
                        if ips:
                            pinned = aiohttp.ClientSession(
                                timeout=timeout, connector=aiohttp.TCPConnector(resolver=_Pinned(host, ips)))
                    if pinned is not None:
                        alt = await self._probe(pinned)
                        if not alt:
                            log.info("Туннель: DNS этого компьютера пока не знает адрес, проверено через публичный DNS")
                            return True, ""
                        why = f"{why}; через публичный DNS: {alt}"
                    await asyncio.sleep(3)
        finally:
            if pinned is not None:
                await pinned.close()
        return False, why

    def alive(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def stop(self) -> None:
        if self._drain:
            self._drain.cancel()
        if self._log:
            try:
                self._log.close()
            except OSError:
                pass
            self._log = None
        if self.proc and self.proc.returncode is None:
            self.proc.terminate()
            try:
                await asyncio.wait_for(self.proc.wait(), 5)
            except asyncio.TimeoutError:
                self.proc.kill()
        self.proc = None
