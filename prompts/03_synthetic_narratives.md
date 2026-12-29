Generate a JSON catalog of short, PII-free templates (max 12 per category) to populate
`subject` and `notes` in CRM `activities` and `tasks`:
- `discovery_call`
- `proposal_follow_up`
- `technical_blocker`
- `account_renewal`

Include safe placeholders such as `{account_name}`, `{stage}`, and `{days_open}`. Do not
generate full rows; the Python script will render them using `random.choice`.