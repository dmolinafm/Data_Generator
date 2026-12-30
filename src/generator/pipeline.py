from __future__ import annotations

import csv
import hashlib
import json
import random
from datetime import date
from pathlib import Path
from typing import Any

from faker import Faker

from .accounts import build_accounts
from .activities import build_activities
from .context import SimContext
from .opportunities import build_opportunities
from .org_chart import build_org_chart
from .tasks import build_tasks

try:
    import yaml
except ImportError as exc:  # pragma: no cover - exercised by environment setup
    raise RuntimeError(
        "PyYAML is required to load config/generator.yaml; install requirements.txt"
    ) from exc


ELIGIBLE_ACCOUNT_OWNER_ROLES = {"AE", "SDR", "Manager"}


def _load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, dict):
        raise ValueError("generator.yaml must contain a mapping")
    return config


def _parse_range(value: Any, name: str) -> tuple[int, int]:
    if (
        not isinstance(value, (list, tuple))
        or len(value) != 2
        or not all(isinstance(item, int) and not isinstance(item, bool) for item in value)
    ):
        raise ValueError(f"{name} must be a [min, max] integer range")
    minimum, maximum = value
    if minimum < 0 or minimum > maximum:
        raise ValueError(f"{name} must satisfy 0 <= min <= max")
    return minimum, maximum


def _parse_date(value: Any, name: str) -> date:
    try:
        return date.fromisoformat(str(value))
    except ValueError as exc:
        raise ValueError(f"{name} must use ISO-8601 YYYY-MM-DD format") from exc


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _null_rates(tables: dict[str, list[dict]]) -> dict[str, dict[str, float]]:
    result: dict[str, dict[str, float]] = {}
    for module, rows in tables.items():
        if not rows:
            result[module] = {}
            continue
        result[module] = {
            column: sum(row.get(column) is None or row.get(column) == "" for row in rows)
            / len(rows)
            for column in rows[0]
        }
    return result


def _orphan_counts(
    tables: dict[str, list[dict]]
) -> tuple[dict[str, int], int]:
    employee_ids = {row["employee_id"] for row in tables["org_chart"]}
    account_ids = {row["account_id"] for row in tables["accounts"]}
    opportunity_ids = {
        row["opportunity_id"] for row in tables["opportunities"]
    }

    checks = {
        "org_chart.manager_id": sum(
            row["manager_id"] is not None
            and row["manager_id"] not in employee_ids
            for row in tables["org_chart"]
        ),
        "accounts.owner_id": sum(
            row["owner_id"] not in employee_ids for row in tables["accounts"]
        ),
        "opportunities.account_id": sum(
            row["account_id"] not in account_ids
            for row in tables["opportunities"]
        ),
        "opportunities.owner_id": sum(
            row["owner_id"] not in employee_ids
            for row in tables["opportunities"]
        ),
        "activities.opportunity_id": sum(
            row["opportunity_id"] not in opportunity_ids
            for row in tables["activities"]
        ),
        "activities.account_id": sum(
            row["account_id"] not in account_ids
            for row in tables["activities"]
        ),
        "activities.actor_id": sum(
            row["actor_id"] not in employee_ids
            for row in tables["activities"]
        ),
        "tasks.assignee_id": sum(
            row["assignee_id"] not in employee_ids
            for row in tables["tasks"]
        ),
        "tasks.related_account_id": sum(
            row["related_account_id"] not in account_ids
            for row in tables["tasks"]
        ),
        "tasks.related_opp_id": sum(
            row["related_opp_id"] is not None
            and row["related_opp_id"] not in opportunity_ids
            for row in tables["tasks"]
        ),
    }
    return checks, sum(checks.values())


def _temporal_and_status_checks(
    tables: dict[str, list[dict]]
) -> tuple[dict[str, int], int]:
    employee_lookup = {
        row["employee_id"]: row for row in tables["org_chart"]
    }
    account_lookup = {
        row["account_id"]: row for row in tables["accounts"]
    }
    opportunity_lookup = {
        row["opportunity_id"]: row for row in tables["opportunities"]
    }

    checks = {
        "org_chart.invalid_root": sum(
            (row["manager_id"] is None) != (row["level"] == 1)
            for row in tables["org_chart"]
        ),
        "org_chart.invalid_manager_level": sum(
            row["manager_id"] is not None
            and (
                row["manager_id"] not in employee_lookup
                or employee_lookup[row["manager_id"]]["level"] >= row["level"]
            )
            for row in tables["org_chart"]
        ),
        "accounts.updated_before_created": sum(
            date.fromisoformat(row["updated_at"])
            < date.fromisoformat(row["created_at"])
            for row in tables["accounts"]
        ),
        "opportunities.close_before_created": sum(
            date.fromisoformat(row["close_date"])
            < date.fromisoformat(row["created_at"])
            for row in tables["opportunities"]
        ),
        "opportunities.non_positive_amount": sum(
            row["amount"] <= 0 for row in tables["opportunities"]
        ),
        "opportunities.owner_mismatch": sum(
            row["owner_id"] != account_lookup[row["account_id"]]["owner_id"]
            for row in tables["opportunities"]
        ),
        "activities.outside_opportunity_lifecycle": sum(
            date.fromisoformat(row["activity_date"])
            < date.fromisoformat(
                opportunity_lookup[row["opportunity_id"]]["created_at"]
            )
            or date.fromisoformat(row["activity_date"])
            > date.fromisoformat(
                opportunity_lookup[row["opportunity_id"]]["close_date"]
            )
            for row in tables["activities"]
        ),
        "activities.account_mismatch": sum(
            opportunity_lookup[row["opportunity_id"]]["account_id"]
            != row["account_id"]
            for row in tables["activities"]
        ),
        "tasks.due_before_created": sum(
            date.fromisoformat(row["due_date"])
            < date.fromisoformat(row["created_at"])
            for row in tables["tasks"]
        ),
        "tasks.completion_status_mismatch": sum(
            (row["status"] == "Done") != (row["completed_at"] is not None)
            for row in tables["tasks"]
        ),
        "tasks.related_opportunity_account_mismatch": sum(
            row["related_opp_id"] is not None
            and opportunity_lookup[row["related_opp_id"]]["account_id"]
            != row["related_account_id"]
            for row in tables["tasks"]
        ),
    }
    return checks, sum(checks.values())


def _column_type(column: str, rows: list[dict]) -> str:
    if column.endswith("_id") or column in {"name", "account_name", "role", "segment", "stage", "status", "activity_type"}:
        return "string"
    if column == "active":
        return "boolean"
    if column == "level":
        return "integer"
    if column == "amount":
        return "float"
    if column.endswith("_at") or column.endswith("_date"):
        return "date"
    values = [row.get(column) for row in rows if row.get(column) is not None]
    if not values:
        return "unknown"
    if all(isinstance(value, bool) for value in values):
        return "boolean"
    if all(isinstance(value, int) and not isinstance(value, bool) for value in values):
        return "integer"
    if all(isinstance(value, float) for value in values):
        return "float"
    return "string"


def _build_data_dictionary(tables: dict[str, list[dict]]) -> dict[str, list[dict]]:
    primary_keys = {
        "org_chart": "employee_id",
        "accounts": "account_id",
        "opportunities": "opportunity_id",
        "activities": "activity_id",
        "tasks": "task_id",
    }
    foreign_keys = {
        "org_chart": {"manager_id": "org_chart.employee_id"},
        "accounts": {"owner_id": "org_chart.employee_id"},
        "opportunities": {
            "account_id": "accounts.account_id",
            "owner_id": "org_chart.employee_id",
        },
        "activities": {
            "opportunity_id": "opportunities.opportunity_id",
            "account_id": "accounts.account_id",
            "actor_id": "org_chart.employee_id",
        },
        "tasks": {
            "assignee_id": "org_chart.employee_id",
            "related_account_id": "accounts.account_id",
            "related_opp_id": "opportunities.opportunity_id",
        },
    }

    dictionary: dict[str, list[dict]] = {}
    for table_name, rows in tables.items():
        columns = list(rows[0]) if rows else []
        dictionary[table_name] = [
            {
                "name": column,
                "type": _column_type(column, rows),
                "nullable": any(row.get(column) is None for row in rows),
                "primary_key": column == primary_keys[table_name],
                "foreign_key": foreign_keys[table_name].get(column),
            }
            for column in columns
        ]
    return dictionary


def _dataset_hash(tables: dict[str, list[dict]]) -> str:
    serialized = json.dumps(tables, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _build_manifest(
    tables: dict[str, list[dict]],
    config: dict[str, Any],
    configured_employee_range: tuple[int, int],
    configured_accounts_per_owner_range: tuple[int, int],
) -> dict[str, Any]:
    orphan_counts, orphans_count = _orphan_counts(tables)
    temporal_and_status_counts, temporal_and_status_violations = (
        _temporal_and_status_checks(tables)
    )
    if orphans_count or temporal_and_status_violations:
        raise ValueError(
            "Generated dataset failed referential or temporal/status validation"
        )
    eligible_owner_counts = [
        sum(
            row["account_id"] != ""
            and row["owner_id"] == owner_id
            for row in tables["accounts"]
        )
        for owner_id in {
            row["owner_id"]
            for row in tables["accounts"]
        }
    ]
    observed_accounts_per_owner = (
        [min(eligible_owner_counts), max(eligible_owner_counts)]
        if eligible_owner_counts
        else [0, 0]
    )
    return {
        "seed": config["run"]["seed"],
        "row_counts": {name: len(rows) for name, rows in tables.items()},
        "null_rates": _null_rates(tables),
        "orphan_counts": orphan_counts,
        "orphans_count": orphans_count,
        "temporal_and_status_checks": temporal_and_status_counts,
        "temporal_and_status_violations": temporal_and_status_violations,
        "dataset_hash": _dataset_hash(tables),
        "range_comparison": {
            "employees": {
                "configured": list(configured_employee_range),
                "observed": len(tables["org_chart"]),
                "within_configured": configured_employee_range[0]
                <= len(tables["org_chart"])
                <= configured_employee_range[1],
            },
            "accounts_per_executive": {
                "configured": list(configured_accounts_per_owner_range),
                "observed": observed_accounts_per_owner,
                "within_configured": all(
                    configured_accounts_per_owner_range[0] <= count
                    <= configured_accounts_per_owner_range[1]
                    for count in eligible_owner_counts
                ),
                "eligible_active_owner_count": len(eligible_owner_counts),
                "eligible_roles": sorted(ELIGIBLE_ACCOUNT_OWNER_ROLES),
            },
        },
    }


def run_pipeline(
    seed: int | None = None,
    locale: str | None = None,
    config_path: str | Path | None = None,
) -> dict[str, list[dict]]:
    repository_root = Path(__file__).resolve().parents[2]
    resolved_config_path = (
        Path(config_path)
        if config_path is not None
        else repository_root / "config" / "generator.yaml"
    )
    config = _load_config(resolved_config_path)

    run_config = config.get("run", {})
    volumes = config.get("volumes", {})
    resolved_seed = seed if seed is not None else run_config.get("seed")
    resolved_locale = locale or run_config.get("locale", "es_MX")
    if not isinstance(resolved_seed, int):
        raise ValueError("run.seed must be an integer")

    employee_range = _parse_range(volumes.get("employees"), "volumes.employees")
    accounts_per_owner_range = _parse_range(
        volumes.get("accounts_per_executive"),
        "volumes.accounts_per_executive",
    )
    opportunities_range = _parse_range(
        volumes.get("opportunities_per_account"),
        "volumes.opportunities_per_account",
    )
    activities_range = _parse_range(
        volumes.get("activities_per_opp"),
        "volumes.activities_per_opp",
    )
    tasks_range = _parse_range(
        volumes.get("tasks_per_account"),
        "volumes.tasks_per_account",
    )
    date_range = config.get("run", {}).get("date_range", {})
    date_start = _parse_date(date_range.get("start"), "run.date_range.start")
    date_end = _parse_date(date_range.get("end"), "run.date_range.end")

    rng = random.Random(resolved_seed)
    fake = Faker(resolved_locale)
    fake.seed_instance(resolved_seed)

    ctx = SimContext(
        rng=rng,
        fake=fake,
        employees=[],
        accounts=[],
        opportunities=[],
    )

    org_chart = build_org_chart(ctx, employee_range)
    accounts = build_accounts(
        ctx,
        org_chart,
        accounts_per_owner_range,
        date_start,
    )
    opportunities = build_opportunities(
        ctx,
        accounts,
        opportunities_range,
        date_start,
        date_end,
    )
    activities = build_activities(
        ctx,
        opportunities,
        accounts,
        activities_range,
    )
    tasks = build_tasks(
        ctx,
        org_chart,
        accounts,
        opportunities,
        tasks_range,
        date_start,
        date_end,
    )

    tables = {
        "org_chart": org_chart,
        "accounts": accounts,
        "opportunities": opportunities,
        "activities": activities,
        "tasks": tasks,
    }
    run_config["seed"] = resolved_seed
    manifest = _build_manifest(
        tables,
        config,
        employee_range,
        accounts_per_owner_range,
    )
    data_dictionary = _build_data_dictionary(tables)

    output_dir = Path(run_config.get("output_dir", "./data/processed"))
    if not output_dir.is_absolute():
        output_dir = repository_root / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    output_format = run_config.get("format", "csv")
    if output_format == "csv":
        for name, rows in tables.items():
            _write_csv(output_dir / f"{name}.csv", rows)
    elif output_format == "parquet":
        try:
            import pandas as pd
        except ImportError as exc:
            raise RuntimeError(
                "pandas and pyarrow are required for Parquet output"
            ) from exc

        for name, rows in tables.items():
            pd.DataFrame(rows).to_parquet(output_dir / f"{name}.parquet")
    else:
        raise ValueError("run.format must be 'csv' or 'parquet'")

    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "data_dictionary.json").write_text(
        json.dumps(data_dictionary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    return tables
if __name__ == "__main__":
    import argparse
    import inspect

    parser = argparse.ArgumentParser(description="Run the synthetic CRM data generator.")
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Optional path to generator.yaml",
    )
    args = parser.parse_args()

    sig = inspect.signature(run_pipeline)
    if args.config and "config_path" in sig.parameters:
        tables = run_pipeline(config_path=args.config)
    elif args.config and len(sig.parameters) >= 1:
        tables = run_pipeline(args.config)
    else:
        tables = run_pipeline()

    summary = ", ".join(f"{name}={len(rows)}" for name, rows in tables.items())
    print(f"Generated tables: {summary}")
