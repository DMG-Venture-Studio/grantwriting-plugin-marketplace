#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== grantwriter e2e dry-run starting =="

# 1. RFP analysis on sample HRSA NOFO
echo "[1/7] rfp-analysis on sample HRSA NOFO..."
uv run python skills/rfp-analysis/scripts/rfp_extractor.py \
  skills/rfp-analysis/examples/sample-hrsa-nofo.pdf \
  /tmp/gw_req_map.json

uv run python skills/rfp-analysis/scripts/requirements_map_validate.py /tmp/gw_req_map.json

# 2. OKB validation on sample OKB
echo "[2/7] OKB validate on sample-okb..."
uv run python skills/organizational-knowledge-base/scripts/okb_validate.py \
  skills/organizational-knowledge-base/examples/sample-okb

# 3. Self-score a sample needs-statement draft
echo "[3/7] proposal-drafting self-score on sample needs statement..."
uv run python skills/proposal-drafting/scripts/self_score.py \
  --rubric tests/fixtures/proposal_drafting/rubric.json \
  --draft skills/proposal-drafting/examples/needs-statement-v2-after-self-score.md \
  --out /tmp/gw_needs_score.json

# 4. Reconcile a budget via budget-narrative
echo "[4/7] budget-narrative reconciliation..."
uv run python skills/budget-narrative/scripts/budget_reconciliation.py \
  skills/budget-narrative/examples/federal-budget.xlsx \
  skills/budget-narrative/examples/federal-budget-narrative.md \
  --out /tmp/gw_budget_recon.json

# 5. Run peer-review-simulation on the same draft
echo "[5/7] peer-review-simulation (skeptical_federal_po)..."
uv run python skills/peer-review-simulation/scripts/rubric_score.py \
  --rubric tests/fixtures/proposal_drafting/rubric.json \
  --draft skills/proposal-drafting/examples/needs-statement-v2-after-self-score.md \
  --persona skeptical_federal_po \
  --funder-ref hrsa-fictional \
  --out /tmp/gw_review_memo.json

# 6. Emit a funder-policy-compliance disclosure log entry
echo "[6/7] funder-policy-compliance disclosure log append..."
EVENT_FILE=/tmp/gw_event.json
LOG_FILE=/tmp/gw_disclosure.jsonl
rm -f "$LOG_FILE"
python3 -c "
import json, uuid, datetime, hashlib
event = {
    'event_id': str(uuid.uuid4()),
    'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'tool_name': 'proposal-drafting',
    'skill': 'proposal-drafting',
    'section': 'needs_statement',
    'user': 'e2e-dryrun',
    'funder_ref': 'hrsa-fictional',
    'application_id': 'e2e-dryrun-app',
    'input_summary_hash': hashlib.sha256(b'e2e dryrun input').hexdigest(),
    'output_summary_hash': hashlib.sha256(b'e2e dryrun output').hexdigest(),
    'policy_profile': 'permissive',
    'action_type': 'draft',
}
with open('$EVENT_FILE', 'w') as f:
    json.dump(event, f)
"
uv run python skills/funder-policy-compliance/scripts/disclosure_log.py append "$LOG_FILE" "$EVENT_FILE"

# 7. plugin-validator clean
echo "[7/7] plugin-validator..."
uv run python scripts/validate_plugin.py

echo "== grantwriter e2e dry-run PASS =="
