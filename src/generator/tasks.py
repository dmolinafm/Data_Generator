from datetime import date

from .context import SimContext
from .date_utils import date_between, iso


def build_tasks(
    ctx: SimContext,
    org_chart: list[dict],
    accounts: list[dict],
    opportunities: list[dict],
    tasks_per_account_range: tuple[int, int],
    date_start: date,
    date_end: date,
) -> list[dict]:
    active_assignees = [
        employee["employee_id"] for employee in org_chart if employee["active"]
    ]
    tasks: list[dict] = []
    opportunities_by_account: dict[str, list[dict]] = {}
    for opportunity in opportunities:
        opportunities_by_account.setdefault(opportunity["account_id"], []).append(
            opportunity
        )

    for account in accounts:
        task_count = ctx.rng.randint(*tasks_per_account_range)
        related_opportunities = opportunities_by_account.get(account["account_id"], [])
        for _ in range(task_count):
            created_at = date_between(ctx.rng, date_start, date_end)
            due_date = date_between(ctx.rng, created_at, date_end)
            status = ctx.rng.choice(("Open", "In Progress", "Done"))
            related_opp = (
                ctx.rng.choice(related_opportunities)["opportunity_id"]
                if related_opportunities and ctx.rng.random() < 0.70
                else None
            )
            tasks.append(
                {
                    "task_id": f"TSK-{len(tasks) + 1:06d}",
                    "assignee_id": ctx.rng.choice(active_assignees),
                    "related_account_id": account["account_id"],
                    "related_opp_id": related_opp,
                    "created_at": iso(created_at),
                    "due_date": iso(due_date),
                    "status": status,
                    "completed_at": iso(due_date) if status == "Done" else None,
                }
            )

    return tasks
