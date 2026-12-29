# Schema Contract & Cardinalities

| Module | PK | Main FKs | Cardinality / Business Rule |
| :--- | :--- | :--- | :--- |
| `org_chart` | `employee_id` | `manager_id -> employee_id` | Acyclic tree; `level` 1..N; roles: `AE`, `SDR`, `Manager`, `Ops` |
| `accounts` | `account_id` | `owner_id -> employee_id` | Active employees only with sales/support roles |
| `opportunities` | `opportunity_id` | `account_id`, `owner_id` | `close_date >= created_at`; `amount > 0` unless disqualified |
| `activities` | `activity_id` | `opportunity_id` (nullable), `account_id`, `actor_id -> employee_id` | `activity_date` bounded within the account/opportunity lifecycle |
| `tasks` | `task_id` | `assignee_id -> employee_id`, `related_account_id`, `related_opp_id` | `due_date >= created_at`; `completed_at` populated only when `status == 'Done'` |

## Invariants (Assertions)
- `orphans_count == 0` across all foreign keys.
- `month_end_spike`: optional higher weight on the last 3 days of the month to simulate closing pushes.
- `dirty_data_rate` (optional, default `0.0`): inject controlled nulls, casing drift, or duplicates *after* validating the golden set.