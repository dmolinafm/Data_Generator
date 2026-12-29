from datetime import date

from .context import SimContext
from .date_utils import date_between, iso


STAGES = ("Prospecting", "Qualification", "Proposal", "Negotiation", "Closed Won")


def build_opportunities(
    ctx: SimContext,
    accounts: list[dict],
    opportunities_per_account_range: tuple[int, int],
    date_start: date,
    date_end: date,
) -> list[dict]:
    opportunities: list[dict] = []

    for account in accounts:
        opportunity_count = ctx.rng.randint(*opportunities_per_account_range)
        for _ in range(opportunity_count):
            created_at = date_between(ctx.rng, date_start, date_end)
            close_date = date_between(ctx.rng, created_at, date_end)
            opportunities.append(
                {
                    "opportunity_id": f"OPP-{len(opportunities) + 1:06d}",
                    "account_id": account["account_id"],
                    "owner_id": account["owner_id"],
                    "name": ctx.fake.bs(),
                    "amount": round(ctx.rng.uniform(1_000, 500_000), 2),
                    "created_at": iso(created_at),
                    "close_date": iso(close_date),
                    "stage": ctx.rng.choice(STAGES),
                }
            )

    ctx.opportunities = opportunities
    return opportunities
