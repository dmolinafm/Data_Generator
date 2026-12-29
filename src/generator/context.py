from dataclasses import dataclass
import random

from faker import Faker


@dataclass
class SimContext:
    rng: random.Random
    fake: Faker
    employees: list[dict]
    accounts: list[dict]
    opportunities: list[dict]
