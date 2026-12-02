#!/usr/bin/env bash
# Sensor of the software factory loop.
# Exits 0 only when every exit criterion of the story holds:
#   1. the story bundle exists and lists its scenarios
#   2. every scenario has a test that names its Scenario ID
#   3. every scenario is named by a commit that also changes the file holding its test
#   4. backend, frontend and end-to-end suites pass in Docker on fresh images
#   5. the working tree is clean (orchestrator-log/ holds the loop's local log and is ignored)
#   6. every frontend component is rendered by the app (no component lives only in its test)
#   7. scenarios were first implemented in the order INFRA, BE, FE, E2E (story-level scenarios)
# Usage: scripts/story-verification/verify-story.sh <STORY-ID> [--skip-suites]
set -uo pipefail

STORY="${1:?usage: verify-story.sh <STORY-ID> [--skip-suites]}"
SKIP_SUITES="${2:-}"
cd "$(git rev-parse --show-toplevel)" || exit 2

FAILED=0
pass() { echo "PASS  $1"; }
fail() { echo "FAIL  $1"; FAILED=1; }

# Criteria 1 to 3 (traceability) and 6 (reachable components).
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

test_files = {
    str(path): path.read_text()
    for pattern in ("tests/**/*.py", "frontend/src/**/*.test.ts", "frontend/src/**/*.test.tsx")
    for path in pathlib.Path(".").glob(pattern)
}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


commits = [line.split("\x1f", 2) for line in git("log", "--all", "--format=%H%x1f%ct%x1f%s").splitlines()]
changed_files = {}


def files_of(sha):
    if sha not in changed_files:
        changed_files[sha] = set(git("show", "--name-only", "--format=", sha).split())
    return changed_files[sha]


def snake(scenario_id):
    return re.sub(r"[-.]", "_", scenario_id.lower())


def tests_of(scenario_id):
    return {path for path, body in test_files.items() if scenario_id in body or snake(scenario_id) in body}


def numbers_in(subject, prefix):
    numbers = set()
    pattern = re.escape(prefix) + r"-(S\d+(?:\s*(?:\.\.|through|to|and|,)\s*S?\d+)*)"
    for match in re.finditer(pattern, subject):
        found = [int(n) for n in re.findall(r"\d+", match.group(1))]
        if re.search(r"\.\.|through|to", match.group(1)) and len(found) == 2:
            numbers.update(range(found[0], found[1] + 1))
        else:
            numbers.update(found)
    return numbers


def implemented_at(scenario_id, test_paths):
    """Time of the first commit that names the scenario and changes its test."""
    prefix, number = scenario_id.rsplit("-S", 1)
    times = [
        int(when)
        for sha, when, subject in commits
        if int(number) in numbers_in(subject, prefix) and files_of(sha) & test_paths
    ]
    return min(times) if times else None


def layer_of(scenario_id):
    if "-STORY-" in scenario_id:
        return "E2E"
    return scenario_id.split("-")[1]


missing_tests, missing_commits, first_commit = [], [], {}
for scenario_id in ids:
    if scenario_id in exempt:
        print(f"INFO  {scenario_id} accepted by exemption: {exempt[scenario_id]}")
        continue
    test_paths = tests_of(scenario_id)
    if not test_paths:
        missing_tests.append(scenario_id)
        continue
    when = implemented_at(scenario_id, test_paths)
    if when is None:
        missing_commits.append(scenario_id)
    else:
        first_commit[scenario_id] = when

if missing_tests:
    print("FAIL  2. scenarios without a test: " + ", ".join(missing_tests))
else:
    print("PASS  2. every scenario has a test naming its Scenario ID")
if missing_commits:
    print("FAIL  3. scenarios without a commit that also changes their test: " + ", ".join(missing_commits))
else:
    print("PASS  3. every scenario is named by a commit that also changes its test")

sources = [p for p in pathlib.Path("frontend/src").rglob("*.tsx") if ".test." not in p.name]
orphans = [
    component.stem
    for component in pathlib.Path("frontend/src/components").glob("*.tsx")
    if ".test." not in component.name
    and not any(
        re.search(rf"from \"\./(components/)?{component.stem}\"", source.read_text())
        for source in sources
        if source != component
    )
]
if orphans:
    print("FAIL  6. components not rendered by the app: " + ", ".join(sorted(orphans)))
else:
    print("PASS  6. every frontend component is rendered by the app")
order_violations = []
order_key = f"ORDER:{story}"
if order_key in exempt:
    print(f"INFO  order check of {story} accepted by exemption: {exempt[order_key]}")
else:
    layers = ["INFRA", "BE", "FE", "E2E"]
    for earlier_index, earlier in enumerate(layers):
        for later in layers[earlier_index + 1 :]:
            for later_id, later_time in first_commit.items():
                if layer_of(later_id) != later:
                    continue
                for earlier_id, earlier_time in first_commit.items():
                    if layer_of(earlier_id) == earlier and earlier_time > later_time:
                        order_violations.append(f"{later_id} before {earlier_id}")
if order_violations:
    print("FAIL  7. INFRA, BE, FE, E2E order broken: " + ", ".join(sorted(set(order_violations))[:10]))
elif order_key not in exempt:
    print("PASS  7. scenarios were first implemented in the order INFRA, BE, FE, E2E")
sys.exit(1 if missing_tests or missing_commits or orphans or order_violations else 0)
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
