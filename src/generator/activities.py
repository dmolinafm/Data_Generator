from datetime import date

from .context import SimContext
from .date_utils import date_between, iso


def build_activities(
    ctx: SimContext,
    opportunities: list[dict],
    accounts: list[dict],
    activities_per_opportunity_range: tuple[int, int],
) -> list[dict]:
    account_lookup = {account["account_id"]: account for account in accounts}
    activities: list[dict] = []

    for opportunity in opportunities:
        activity_count = ctx.rng.randint(*activities_per_opportunity_range)
        account = account_lookup[opportunity["account_id"]]
        created_at = date.fromisoformat(opportunity["created_at"])
        close_date = date.fromisoformat(opportunity["close_date"])

        for _ in range(activity_count):
            activity_date = date_between(ctx.rng, created_at, close_date)
            activities.append(
                {
                    "activity_id": f"ACT-{len(activities) + 1:06d}",
                    "opportunity_id": opportunity["opportunity_id"],
                    "account_id": account["account_id"],
                    "actor_id": ctx.rng.choice(ctx.employees)["employee_id"],
                    "activity_date": iso(activity_date),
                    "activity_type": ctx.rng.choice(
                        ("Call", "Email", "Meeting", "Demo")
                    ),
                }
            )

    return activities
