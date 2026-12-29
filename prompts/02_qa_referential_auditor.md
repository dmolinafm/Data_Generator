Review the data quality report (`manifest.json` + 20-row sample per table) from a
synthetic CRM generator run.

Check for:
- Cycles in `manager_id` or inactive managers assigned to new accounts.
- Large deviations between configured vs. observed `win_rate`.
- Distributions of `due_date` and `activity_date` (detect unnatural weekend spikes).

Output: PASS/FAIL per module, SQL or Python assertions to reproduce each issue, and the
exact patch needed in `generator.yaml` or the sampling logic.