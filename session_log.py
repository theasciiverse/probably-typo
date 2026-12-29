"""The session log. LOG_LEVEL=info writes the days, customers and what each Enter did to standard error,
LOG_LEVEL=debug also every key and the state of the shop after it:

    LOG_LEVEL=debug probably-typo 2>typo.log

Without the variable, or when standard error is the terminal the game draws on, nothing is written."""

import logging
import os
import sys

import lang
from game import Bottle, Shop

log = logging.getLogger("probably_typo")
log.addHandler(logging.NullHandler())
log.propagate = False
log.setLevel(logging.CRITICAL + 1)


def start_log(version: str) -> None:
    level = {"debug": logging.DEBUG, "info": logging.INFO, "warn": logging.WARNING, "warning": logging.WARNING,
             "error": logging.ERROR}.get(os.environ.get("LOG_LEVEL", "").strip().lower())
    if level is None or sys.stderr is None or sys.stderr.isatty():
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(relativeCreated)d %(levelname)s %(message)s"))
    log.addHandler(handler)
    log.setLevel(level)
    log.info("start version=%s language=%s", version, lang.current)


def label(thing) -> str:
    if isinstance(thing, Bottle):
        return f"{thing.key}:{thing.ml}/{thing.capacity}"
    return thing.key


def customer(shop: Shop) -> str:
    who = shop.customer
    if not who:
        return "customer=none"
    if who.rent:
        return f"customer=landlord rent={who.rent}"
    if who.wants:
        return f"customer=buyer wants={who.wants.key}" + (f":{who.ml}" if who.ml else "")
    if who.offers:
        return "customer=seller offers=" + ",".join(f"{label(o.item)}@{o.ask}" for o in who.offers)
    return "customer=served"


def snapshot(shop: Shop, size) -> str:
    """One line with everything a player could see."""
    stock = ",".join(f"{key}={count}" for key, count in shop.stock.items() if count)
    return (f"state size={size.width}x{size.height} day={shop.day} open={int(shop.is_open)} money={shop.money} "
            f"{customer(shop)} table={','.join(map(label, shop.table)) or '-'} starred={len(shop.starred)} "
            f"stock={stock or '-'} gear={','.join(map(label, shop.gear)) or '-'}")
