import json
import tempfile
import unittest
from pathlib import Path

import yaml

from src.generator.pipeline import run_pipeline


class PipelineTest(unittest.TestCase):
    def _config(self, output_dir: Path) -> Path:
        config = {
            "run": {
                "seed": 20261229,
                "locale": "es_MX",
                "date_range": {
                    "start": "2025-01-01",
                    "end": "2025-12-31",
                },
                "output_dir": str(output_dir),
                "format": "csv",
            },
            "volumes": {
                "employees": [20, 20],
                "accounts_per_executive": [1, 1],
                "opportunities_per_account": [1, 1],
                "activities_per_opp": [1, 1],
                "tasks_per_account": [1, 1],
            },
        }
        config_path = output_dir.parent / "generator.yaml"
        config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
        return config_path

    def test_same_seed_is_reproducible_and_generates_dictionary(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            first_dir = root / "first"
            second_dir = root / "second"

            first_tables = run_pipeline(config_path=self._config(first_dir))
            first_manifest = json.loads(
                (first_dir / "manifest.json").read_text(encoding="utf-8")
            )
            second_tables = run_pipeline(config_path=self._config(second_dir))
            second_manifest = json.loads(
                (second_dir / "manifest.json").read_text(encoding="utf-8")
            )

            self.assertEqual(first_tables, second_tables)
            self.assertEqual(
                first_manifest["dataset_hash"],
                second_manifest["dataset_hash"],
            )
            self.assertTrue((first_dir / "data_dictionary.json").exists())

    def test_foreign_keys_and_temporal_status_invariants(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            output_dir = root / "output"
            tables = run_pipeline(config_path=self._config(output_dir))
            manifest = json.loads(
                (output_dir / "manifest.json").read_text(encoding="utf-8")
            )

            employee_ids = {row["employee_id"] for row in tables["org_chart"]}
            account_ids = {row["account_id"] for row in tables["accounts"]}
            opportunity_ids = {
                row["opportunity_id"] for row in tables["opportunities"]
            }

            self.assertEqual(manifest["orphans_count"], 0)
            self.assertEqual(manifest["temporal_and_status_violations"], 0)
            self.assertTrue(
                all(
                    row["owner_id"] in employee_ids
                    and any(
                        employee["employee_id"] == row["owner_id"]
                        and employee["active"]
                        and employee["role"] in {"AE", "SDR", "Manager"}
                        for employee in tables["org_chart"]
                    )
                    for row in tables["accounts"]
                )
            )
            self.assertTrue(
                all(
                    row["account_id"] in account_ids
                    and row["owner_id"] in employee_ids
                    for row in tables["opportunities"]
                )
            )
            self.assertTrue(
                all(
                    row["opportunity_id"] in opportunity_ids
                    and row["account_id"] in account_ids
                    and row["actor_id"] in employee_ids
                    for row in tables["activities"]
                )
            )
            self.assertTrue(
                all(
                    row["assignee_id"] in employee_ids
                    and row["related_account_id"] in account_ids
                    and (
                        row["related_opp_id"] is None
                        or row["related_opp_id"] in opportunity_ids
                    )
                    for row in tables["tasks"]
                )
            )


if __name__ == "__main__":
    unittest.main()
