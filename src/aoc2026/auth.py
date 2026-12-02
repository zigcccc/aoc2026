"""Turn your browser's adventofcode.com login (via GitHub) into an aocd session token.

AoC has no API token: logging in sets a `session` cookie on adventofcode.com. We read that
cookie from the browser's cookie store and save it where aocd looks for it.
"""

import os
from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from typing import Any

import browser_cookie3
from aocd.exceptions import DeadTokenError
from aocd.models import AOCD_CONFIG_DIR, User
from aocd.utils import get_owner

TOKEN_FILE = AOCD_CONFIG_DIR / "token"
DOMAIN = "adventofcode.com"

_APP_SUPPORT = Path.home() / "Library" / "Application Support"


def _dia(cookie_file: str | None = None, domain_name: str = "") -> Any:
    """Dia (The Browser Company) is Chromium-based but not built into browser_cookie3."""
    return browser_cookie3.ChromiumBased(
        browser="Dia",
        cookie_file=cookie_file,
        domain_name=domain_name,
        osx_key_service="Dia Safe Storage",
        osx_key_user="Dia",
    ).load()


# Chromium browsers keep one cookie DB per profile; browser_cookie3 only reads the first it finds,
# so list every profile explicitly. Searched in this order: the browser you use goes first.
_CHROMIUM_ROOTS: dict[str, tuple[Callable[..., Any], Path]] = {
    "Dia": (_dia, _APP_SUPPORT / "Dia" / "User Data"),
    "Chrome": (browser_cookie3.chrome, _APP_SUPPORT / "Google" / "Chrome"),
    "Arc": (browser_cookie3.arc, _APP_SUPPORT / "Arc" / "User Data"),
    "Brave": (browser_cookie3.brave, _APP_SUPPORT / "BraveSoftware" / "Brave-Browser"),
    "Edge": (browser_cookie3.edge, _APP_SUPPORT / "Microsoft Edge"),
}
_OTHER_BROWSERS: dict[str, Callable[..., Any]] = {
    "Firefox": browser_cookie3.firefox,
    "Safari": browser_cookie3.safari,
}


class AuthError(Exception):
    pass


def _browser_cookie_jars() -> Iterator[tuple[str, Callable[[], Any]]]:
    for name, (loader, root) in _CHROMIUM_ROOTS.items():
        for cookie_file in sorted(root.glob("*/Cookies")):
            label = f"{name} ({cookie_file.parent.name})"
            yield label, partial(loader, cookie_file=str(cookie_file), domain_name=DOMAIN)
    for name, other in _OTHER_BROWSERS.items():
        yield name, partial(other, domain_name=DOMAIN)


def _session_cookies() -> Iterator[tuple[str, str]]:
    """Yield (token, source) for each distinct AoC session cookie, one browser profile at a time.

    Lazy on purpose: each Chromium jar asks the Keychain for its key, so stop reading as soon as
    the caller has found a live token.
    """
    seen: set[str] = set()
    for label, load_jar in _browser_cookie_jars():
        try:
            jar = load_jar()
        except Exception:  # missing browser, locked DB, denied keychain, ...
            continue
        for cookie in jar:
            if cookie.name == "session" and cookie.value and cookie.value not in seen:
                seen.add(cookie.value)
                yield cookie.value, label


def _save_token(token: str) -> None:
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(token + "\n")
    TOKEN_FILE.chmod(0o600)


def login() -> User:
    """Find a live AoC session cookie in the browser and store it for aocd."""
    print("Looking for your adventofcode.com login in the browser (macOS may ask for Keychain)...")
    for token, source in _session_cookies():
        try:
            owner = get_owner(token)
        except DeadTokenError:
            continue
        _save_token(token)
        print(f"Logged in as {owner} (cookie from {source}), saved to {TOKEN_FILE}")
        return User(token=token)
    raise AuthError(
        "No live adventofcode.com session found in Dia, Chrome, Arc, Brave, Edge, Firefox or\n"
        "Safari. Log in at https://adventofcode.com (with GitHub) and try again, or paste the\n"
        f"`session` cookie value from devtools into {TOKEN_FILE}."
    )


def _stored_token() -> str | None:
    if env := os.getenv("AOC_SESSION"):
        return env.strip()
    try:
        return TOKEN_FILE.read_text(encoding="utf-8").split()[0]
    except FileNotFoundError, IndexError:
        return None


def get_user() -> User:
    """The current AoC user, re-reading the cookie from the browser if needed."""
    token = _stored_token()
    if token:
        try:
            get_owner(token)
        except DeadTokenError:
            print("Your stored AoC session has expired.")
        else:
            return User(token=token)
    return login()
