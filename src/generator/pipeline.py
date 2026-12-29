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


def run_pipeline(seed: int, locale: str = "es_MX") -> dict[str, list[dict]]:
    rng = random.Random(seed)
    fake = Faker(locale)
    fake.seed_instance(seed)

    ctx = SimContext(
        rng=rng,
        fake=fake,
        employees=[],
        accounts=[],
        opportunities=[],
    )

    org_chart = build_org_chart(ctx)                       # 1. Employees & hierarchy
    accounts = build_accounts(ctx, org_chart)              # 2. Valid owners only
    opportunities = build_opportunities(ctx, accounts)     # 3. Account + owner + dates
    activities = build_activities(ctx, opportunities, accounts)  # 4. Bounded events
    tasks = build_tasks(ctx, org_chart, accounts, opportunities) # 5. Coherent to-dos

    return {
        "org_chart": org_chart,
        "accounts": accounts,
        "opportunities": opportunities,
        "activities": activities,
        "tasks": tasks,
    }