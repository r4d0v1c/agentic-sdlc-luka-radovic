#!/usr/bin/env bash
# Sensor of the software factory loop.
# Exits 0 only when every exit criterion of the story holds:
#   1. the story bundle exists and lists its scenarios
#   2. every scenario has a test that names its Scenario ID
#   3. every scenario is referenced by a commit
#   4. backend, frontend and end-to-end suites pass in Docker on fresh images
#   5. the working tree is clean (orchestrator-log/ holds the loop's own log and is ignored)
# Usage: scripts/story-verification/verify-story.sh <STORY-ID> [--skip-suites]
set -uo pipefail

STORY="${1:?usage: verify-story.sh <STORY-ID> [--skip-suites]}"
SKIP_SUITES="${2:-}"
cd "$(git rev-parse --show-toplevel)" || exit 2

FAILED=0
pass() { echo "PASS  $1"; }
fail() { echo "FAIL  $1"; FAILED=1; }

# Criteria 1 to 3 (traceability): parse the bundle, tests and commit subjects.
if python3 - "$STORY" <<'PY'
import pathlib
import re
import subprocess
import sys

story = sys.argv[1]
domain = story.split("-STORY-")[0].lower()
bundle_file = pathlib.Path(f"docs/user-stories/{domain}.md")
text = bundle_file.read_text() if bundle_file.exists() else ""
start = text.find(f"## {story}:")
if start == -1:
    print(f"FAIL  1. bundle {story} not found in {bundle_file}")
    sys.exit(1)
next_story = re.search(r"^## [A-Z]+-STORY-\d+:", text[start + 3 :], re.M)
section = text[start : start + 3 + next_story.start()] if next_story else text[start:]
ids = re.findall(r"\*\*Scenario ID\*\*:\s*`?([A-Z]+-[A-Z]+-[\d.]+-S\d+)`?", section)
if not ids:
    print(f"FAIL  1. bundle {story} lists no Scenario IDs")
    sys.exit(1)
print(f"PASS  1. bundle {story} lists {len(ids)} scenarios")

exempt = {}
exemptions = pathlib.Path("scripts/story-verification/exemptions.txt")
if exemptions.exists():
    for line in exemptions.read_text().splitlines():
        if "|" in line and not line.startswith("#"):
            scenario, reason = (part.strip() for part in line.split("|", 1))
            exempt[scenario] = reason

test_text = "".join(
    path.read_text()
    for pattern in ("tests/**/*.py", "frontend/src/**/*.test.ts", "frontend/src/**/*.test.tsx")
    for path in pathlib.Path(".").glob(pattern)
)
subjects = subprocess.run(
    ["git", "log", "--all", "--format=%s"], capture_output=True, text=True, check=True
).stdout.splitlines()


def snake(scenario_id):
    return re.sub(r"[-.]", "_", scenario_id.lower())


def numbers_in(subject, prefix):
    numbers = set()
    for match in re.finditer(re.escape(prefix) + r"-(S\d+(?:\s*(?:\.\.|to|and|,)\s*S?\d+)*)", subject):
        found = [int(n) for n in re.findall(r"\d+", match.group(1))]
        if re.search(r"\.\.|to", match.group(1)) and len(found) == 2:
            numbers.update(range(found[0], found[1] + 1))
        else:
            numbers.update(found)
    return numbers


def committed(scenario_id):
    prefix, number = scenario_id.rsplit("-S", 1)
    return any(int(number) in numbers_in(subject, prefix) for subject in subjects)


missing_tests, missing_commits = [], []
for scenario_id in ids:
    if scenario_id in exempt:
        print(f"INFO  {scenario_id} accepted by exemption: {exempt[scenario_id]}")
        continue
    if scenario_id not in test_text and snake(scenario_id) not in test_text:
        missing_tests.append(scenario_id)
    if not committed(scenario_id):
        missing_commits.append(scenario_id)

if missing_tests:
    print("FAIL  2. scenarios without a test: " + ", ".join(missing_tests))
else:
    print("PASS  2. every scenario has a test naming its Scenario ID")
if missing_commits:
    print("FAIL  3. scenarios without a commit: " + ", ".join(missing_commits))
else:
    print("PASS  3. every scenario is referenced by a commit")
sys.exit(1 if missing_tests or missing_commits else 0)
PY
then :; else FAILED=1; fi

# Criterion 4: the same suites as CI, on freshly built images.
if [ "$SKIP_SUITES" = "--skip-suites" ]; then
  echo "SKIP  4. test suites (--skip-suites)"
else
  if docker build -q --target test -t mars-rover-test . >/dev/null &&
     docker run --rm mars-rover-test >/dev/null 2>&1; then
    pass "4a. backend tests (test stage)"
  else
    fail "4a. backend tests (test stage)"
  fi

  if docker build -q --target frontend-test -t mars-rover-frontend-test . >/dev/null &&
     docker run --rm mars-rover-frontend-test >/dev/null 2>&1; then
    pass "4b. frontend tests (frontend-test stage)"
  else
    fail "4b. frontend tests (frontend-test stage)"
  fi

  CONTAINER="factory-sensor-$$"
  trap 'docker rm -f "$CONTAINER" >/dev/null 2>&1' EXIT
  E2E_OK=0
  if docker build -q -t mars-rover . >/dev/null &&
     docker run -d --name "$CONTAINER" -p 8080:8080 mars-rover >/dev/null; then
    for _ in $(seq 1 30); do
      curl -sf http://localhost:8080/ >/dev/null && break
      sleep 1
    done
    docker run --rm --network host mars-rover-test pytest tests/contract -m contract -q >/dev/null 2>&1 && E2E_OK=1
  fi
  if [ "$E2E_OK" -eq 1 ]; then
    pass "4c. end-to-end tests against the runtime container"
  else
    fail "4c. end-to-end tests against the runtime container"
  fi
fi

# Criterion 5: nothing left uncommitted.
if [ -z "$(git status --porcelain -- . ':!orchestrator-log')" ]; then
  pass "5. working tree is clean"
else
  fail "5. working tree has uncommitted changes"
fi

if [ "$FAILED" -eq 0 ]; then
  echo "SENSOR RESULT: PASS ($STORY)"
else
  echo "SENSOR RESULT: FAIL ($STORY)"
fi
exit "$FAILED"
