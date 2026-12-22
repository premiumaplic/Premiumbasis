"""Туннель Cloudflare: безопасный путь от приложения в Telegram к боту на этом компьютере.

Бот запускает tools/cloudflared.exe (лежит в папке бота, в Windows ничего не устанавливается):
    cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8787
Cloudflare выдаёт адрес вида https://слова-через-дефис.trycloudflare.com — бесплатно и без
регистрации. Соединение исходящее: на роутере и в Windows ничего открывать не нужно.
Адрес меняется при каждом запуске — бот сам вписывает новый адрес в кнопку «Приложение».

Если туннель не поднялся (нет файла, нет интернета, Cloudflare недоступен) — бот работает
по-старому, с кнопками в чате, и сообщает об этом владельцу.
"""

import asyncio
import logging
import os
import re
import shutil
import sys
from pathlib import Path

import aiohttp

from bot.config import data_dir, root_dir

log = logging.getLogger("tunnel")
URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
START_TIMEOUT = 45      # секунд на получение адреса
READY_TIMEOUT = 60      # секунд, пока адрес начнёт отвечать (DNS Cloudflare)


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
            return None
        try:
            self.url = await asyncio.wait_for(self._find_url(), START_TIMEOUT)
        except asyncio.TimeoutError:
            log.warning("Cloudflare не выдал адрес за %s с", START_TIMEOUT)
            await self.stop()
            return None
        self._drain = asyncio.create_task(self._read_rest())
        if not await self._wait_ready():
            log.warning("Адрес туннеля не отвечает: %s", self.url)
            await self.stop()
            return None
        log.info("Туннель готов: %s", self.url)
        return self.url

    async def _find_url(self) -> str:
        while True:
            line = await self.proc.stdout.readline()
            if not line:
                raise asyncio.TimeoutError
            text = line.decode("utf-8", "replace")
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
            if " ERR " in text or "error" in text.lower():
                log.info("cloudflared: %s", text[-200:])

    async def _wait_ready(self) -> bool:
        deadline = asyncio.get_running_loop().time() + READY_TIMEOUT
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
            while asyncio.get_running_loop().time() < deadline:
                try:
                    async with session.get(f"{self.url}/api/ping") as resp:
                        if resp.status == 200:
                            return True
                except (aiohttp.ClientError, asyncio.TimeoutError):
                    pass
                await asyncio.sleep(2)
        return False

    def alive(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def stop(self) -> None:
        if self._drain:
            self._drain.cancel()
        if self.proc and self.proc.returncode is None:
            self.proc.terminate()
            try:
                await asyncio.wait_for(self.proc.wait(), 5)
            except asyncio.TimeoutError:
                self.proc.kill()
        self.proc = None
