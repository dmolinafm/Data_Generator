from datetime import date

from .context import SimContext
from .date_utils import date_between, iso


ELIGIBLE_ACCOUNT_OWNER_ROLES = {"AE", "SDR", "Manager"}
SEGMENTS = ("Enterprise", "MidMarket", "SMB")


def build_accounts(
    ctx: SimContext,
    org_chart: list[dict],
    accounts_per_owner_range: tuple[int, int],
    lifecycle_start: date,
) -> list[dict]:
    eligible_owners = [
        employee
        for employee in org_chart
        if employee["active"]
        and employee["role"] in ELIGIBLE_ACCOUNT_OWNER_ROLES
    ]
    accounts: list[dict] = []

    for owner in eligible_owners:
        account_count = ctx.rng.randint(*accounts_per_owner_range)
        for _ in range(account_count):
            created_at = date_between(ctx.rng, lifecycle_start, lifecycle_start)
            accounts.append(
                {
                    "account_id": f"ACC-{len(accounts) + 1:06d}",
                    "account_name": ctx.fake.company(),
                    "owner_id": owner["employee_id"],
                    "segment": ctx.rng.choice(SEGMENTS),
                    "active": True,
                    "created_at": iso(created_at),
                    "updated_at": iso(created_at),
                }
            )

    ctx.accounts = accounts
    return accounts
