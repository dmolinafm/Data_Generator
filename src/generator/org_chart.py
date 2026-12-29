from .context import SimContext


EMPLOYEE_ROLES = ("AE", "SDR", "Manager", "Ops")


def build_org_chart(ctx: SimContext, employee_range: tuple[int, int]) -> list[dict]:
    employee_count = ctx.rng.randint(*employee_range)
    employees: list[dict] = []
    manager_ids: list[str] = []

    for index in range(employee_count):
        if index == 0:
            role = "Manager"
            manager_id = None
            level = 1
        else:
            role = ctx.rng.choices(
                EMPLOYEE_ROLES,
                weights=(45, 20, 10, 25),
                k=1,
            )[0]
            manager_id = ctx.rng.choice(manager_ids)
            level = next(
                employee["level"]
                for employee in employees
                if employee["employee_id"] == manager_id
            ) + 1

        employee_id = f"EMP-{index + 1:06d}"
        employee = {
            "employee_id": employee_id,
            "name": ctx.fake.name(),
            "role": role,
            "manager_id": manager_id,
            "level": level,
            "active": ctx.rng.random() < 0.90,
        }
        employees.append(employee)
        if role == "Manager":
            manager_ids.append(employee_id)

    ctx.employees = employees
    return employees
