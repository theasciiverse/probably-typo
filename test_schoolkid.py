"""The schoolkid never asks for or sells beer, a lighter or matches (ours, not upstream's)."""

import random

from game import NOT_FOR_KIDS, Bottle, Shop


def test_schoolkid() -> None:
    seen: dict[bool, set[str]] = {True: set(), False: set()}
    for seed in range(20):
        shop = Shop(random.Random(seed))
        for key in shop.stock:  # with everything in stock, and with an empty shop
            shop.stock[key] = seed % 2
        for _ in range(1000):
            shop._next_customer()
            customer = shop.customer
            keys = {customer.wants.key} if customer.wants else set()
            for offer in customer.offers:
                thing = offer.item
                if isinstance(thing, Bottle):
                    keys |= {thing.liquid.key} if thing.liquid else set()
                else:
                    keys.add(thing.key)
            seen[customer.name in ("Schoolkid", "小学生")] |= keys
    assert not seen[True] & NOT_FOR_KIDS, seen[True]
    assert len(seen[True]) > 10
    assert NOT_FOR_KIDS <= seen[False]


if __name__ == "__main__":
    test_schoolkid()
    print("the schoolkid is fine")
