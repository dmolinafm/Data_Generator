from datetime import date, timedelta
import random


def iso(value: date) -> str:
    return value.isoformat()


def date_between(rng: random.Random, start: date, end: date) -> date:
    if end < start:
        raise ValueError("date range end must be greater than or equal to start")
    return start + timedelta(days=rng.randint(0, (end - start).days))
