# Sample OKB — Harborline Community Services

FICTIONAL ORGANIZATION. All data in this directory is invented for
demonstration and testing purposes. "Harborline Community Services" does not
exist. Any resemblance to real organizations is coincidental.

This is a complete flat-file Organizational Knowledge Base (OKB) for a
fictional $2.1M community services nonprofit, built to demonstrate and test
the `organizational-knowledge-base` skill.

## Contents

| Path | Description |
|------|-------------|
| `okb.yaml` | Control file (schema_version, created_at) |
| `organization.yaml` | Organization entity |
| `programs/youth-mentoring.yaml` | Youth Mentoring Initiative |
| `programs/food-access.yaml` | Community Food Access Program |
| `programs/housing-navigation.yaml` | Housing Navigation and Stability Services |
| `outcomes/youth-mentoring-2023.yaml` | Youth mentoring outcomes, FY2023 |
| `outcomes/youth-mentoring-2024.yaml` | Youth mentoring outcomes, FY2024 |
| `outcomes/food-access-2023.yaml` | Food access outcomes, FY2023 |
| `outcomes/food-access-2024.yaml` | Food access outcomes, FY2024 |
| `outcomes/housing-navigation-2023.yaml` | Housing navigation outcomes, FY2023 |
| `outcomes/housing-navigation-2024.yaml` | Housing navigation outcomes, FY2024 |
| `staff/maria-chen.yaml` | Executive Director |
| `staff/darius-washington.yaml` | Director of Youth Programs |
| `staff/luz-ramirez.yaml` | Director of Food and Nutrition Programs |
| `staff/james-okonkwo.yaml` | Director of Housing Navigation Services |
| `staff/priya-nair.yaml` | Development Director |
| `board/eleanor-vasquez.yaml` | Board Chair |
| `board/thomas-ibrahim.yaml` | Treasurer |
| `board/simone-oduya.yaml` | Secretary |
| `board/rafael-montoya.yaml` | Member |
| `board/keisha-brooks.yaml` | Member |
| `board/andre-peterson.yaml` | Member |
| `board/linda-nakamura.yaml` | Member |
| `boilerplate/mission.yaml` | Mission and organization overview block |
| `boilerplate/capacity.yaml` | Organizational capacity statement |
| `boilerplate/dei.yaml` | DEI statement |
| `boilerplate/financial-health.yaml` | Financial health narrative |
| `boilerplate/past-performance.yaml` | Past performance and grant track record |
| `boilerplate/letter-intro.yaml` | Cover letter introduction paragraph |
| `boilerplate/logic-model-capacity.yaml` | Logic model inputs/capacity narrative |
| `boilerplate/evaluation-capacity.yaml` | Evaluation capacity narrative |
| `funders/ford-foundation.yaml` | Ford Foundation profile (real name, FICTIONAL awards) |
| `funders/robert-wood-johnson-foundation.yaml` | RWJF profile (real name, FICTIONAL awards) |
| `funders/hrsa-maternal-child-health.yaml` | HRSA MCH Bureau (real agency, FICTIONAL awards) |
| `funders/pacific-coast-community-foundation.yaml` | Entirely fictional community foundation |
| `proposals/ford-foundation-dei-2023.yaml` | Awarded proposal (FICTIONAL) |
| `proposals/hrsa-community-health-2023.yaml` | Awarded federal proposal (FICTIONAL) |
| `proposals/rwjf-health-equity-2022.yaml` | Declined proposal (FICTIONAL) |
| `501c3-letter.md` | Placeholder for 501(c)(3) determination letter |

## Validate

```bash
cd grantwriter
uv run python skills/organizational-knowledge-base/scripts/okb_validate.py \
  skills/organizational-knowledge-base/examples/sample-okb
```

## Retrieve

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type FunderProfile --name "Ford" \
  --path skills/organizational-knowledge-base/examples/sample-okb

uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type BoilerplateBlock --tag mission \
  --path skills/organizational-knowledge-base/examples/sample-okb
```
