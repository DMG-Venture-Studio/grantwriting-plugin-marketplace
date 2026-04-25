"""sam_gov_checker.py — SAM.gov registration and exclusion check for an EIN.

CLI: python sam_gov_checker.py --ein <EIN> [--api-key <KEY>] [--fixture-dir <DIR>]

Modes: (1) fixture-dir/SAM_GOV_FIXTURE_DIR → read recorded JSON, exit 1 if missing;
       (2) api-key/SAM_GOV_API_KEY → live SAM.gov API call;
       (3) offline → stub JSON, exit 0.
Output: JSON to stdout. EIN dashes are replaced with underscores for fixture filenames.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _rfp_utils import sanitize_ein  # noqa: E402

# SAM.gov Entity Information API v3 endpoint
# Docs: https://open.gsa.gov/api/entity-api/
_SAM_GOV_ENDPOINT = "https://api.sam.gov/entity-information/v3/entities"


def _load_fixture(fixture_dir: Path, ein: str) -> dict:
    filename = sanitize_ein(ein) + ".json"  # raises ValueError on malicious EIN
    fixture_path = (fixture_dir / filename).resolve()
    fixture_dir_resolved = fixture_dir.resolve()
    try:
        fixture_path.relative_to(fixture_dir_resolved)  # raises if outside dir
    except ValueError:
        raise ValueError(f"EIN '{ein}' resolves outside fixture_dir") from None
    if not fixture_path.exists():
        raise FileNotFoundError(
            f"Fixture not found: {fixture_path}. "
            f"Expected file '{filename}' in {fixture_dir}"
        )
    with fixture_path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _call_sam_gov_api(ein: str, api_key: str) -> dict:
    """Query SAM.gov Entity Information API; return normalized dict."""
    ein_digits = ein.replace("-", "")
    params = {
        "api_key": api_key,
        "taxpayerIdentificationNumber": ein_digits,
        "includeSections": "entityRegistration",
    }
    url = f"{_SAM_GOV_ENDPOINT}?{urlencode(params)}"
    req = Request(url, headers={"Accept": "application/json"})

    try:
        with urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        return {
            "ein": ein,
            "uei_present": None,
            "excluded": None,
            "error": f"HTTP {exc.code}: {exc.reason}",
        }
    except URLError as exc:
        return {
            "ein": ein,
            "uei_present": None,
            "excluded": None,
            "error": f"Network error: {exc.reason}",
        }

    entities = raw.get("entityData", [])
    if not entities:
        return {
            "ein": ein,
            "uei": None,
            "uei_present": False,
            "excluded": False,
            "name": None,
            "note": "EIN not found in SAM.gov",
        }

    entity = entities[0]
    reg = entity.get("entityRegistration", {})
    exclusion_flag = reg.get("exclusionStatusFlag", "N")
    return {
        "ein": ein,
        "uei": reg.get("ueiSAM"),
        "uei_present": bool(reg.get("ueiSAM")),
        "excluded": exclusion_flag == "Y",
        "name": reg.get("legalBusinessName"),
    }


def check(ein: str, api_key: str | None, fixture_dir: Path | None) -> tuple[dict, int]:
    """Run the SAM.gov check. Returns (result_dict, exit_code)."""
    if fixture_dir is not None:
        try:
            data = _load_fixture(fixture_dir, ein)
            return data, 0
        except FileNotFoundError as exc:
            return {"error": str(exc)}, 1

    if api_key:
        data = _call_sam_gov_api(ein, api_key)
        return data, 0

    # Offline mode
    return {
        "uei_present": None,
        "excluded": None,
        "note": "SAM_GOV_API_KEY not set; skipping live check",
    }, 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check SAM.gov registration and exclusion status for an EIN."
    )
    parser.add_argument("--ein", required=True, help="Employer Identification Number (e.g. 12-3456789)")
    parser.add_argument("--api-key", default=None, help="SAM.gov API key (overrides env SAM_GOV_API_KEY)")
    parser.add_argument("--fixture-dir", default=None, help="Directory of recorded JSON fixtures")
    args = parser.parse_args()
    api_key: str | None = args.api_key or os.environ.get("SAM_GOV_API_KEY")
    fixture_dir_str = args.fixture_dir or os.environ.get("SAM_GOV_FIXTURE_DIR")
    fixture_dir: Path | None = Path(fixture_dir_str) if fixture_dir_str else None

    result, exit_code = check(args.ein, api_key, fixture_dir)
    print(json.dumps(result, indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
