"""Golden-set asserts: runs the real agent (Gemini) on tests/golden/<folder>/*.test.json.

One folder per agent under test. Each folder holds its own *.test.json files and a
test_config.json with that agent's thresholds, for example:
  - tool_trajectory_avg_score: the exact tools and arguments called
  - response_match_score: ROUGE-1 overlap of the final answer with the golden answer

To add an agent (or a sub-agent tested on its own), create tests/golden/<folder>/
and add one line to GOLDEN_SUITES.

Results are saved for every suite (on pass and on fail):
  - test-results/golden_<folder>.csv          one row per turn x metric
  - simple_agent/.adk/eval_history/*.evalset_result.json
                                              full ADK result; shown in the adk web Eval tab
  - test-results/junit.xml                    pytest report (see pytest.ini)
"""

import asyncio
import os
import pathlib

import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator
from google.adk.evaluation.local_eval_set_results_manager import LocalEvalSetResultsManager

AGENT_MODULE = "simple_agent"
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
GOLDEN_DIR = PROJECT_ROOT / "tests" / "golden"
RESULTS_DIR = PROJECT_ROOT / "test-results"

# (golden folder, agent_name): agent_name=None tests root_agent; a name selects
# that sub-agent via root_agent.find_agent(name) and tests it in isolation.
GOLDEN_SUITES = [
    ("root", None),
    # ("billing_agent", "billing_agent"),
]

_HAS_CREDENTIALS = bool(os.getenv("GOOGLE_API_KEY")) or (
    os.getenv("GOOGLE_GENAI_USE_ENTERPRISE", "").upper() == "TRUE"
)


def test_every_golden_folder_is_registered():
    """Offline check: a folder under tests/golden/ that is not in GOLDEN_SUITES would never run."""
    on_disk = {p.name for p in GOLDEN_DIR.iterdir() if p.is_dir() and not p.name.startswith("__")}
    registered = {folder for folder, _ in GOLDEN_SUITES}
    assert on_disk == registered, (
        f"Unregistered folders: {sorted(on_disk - registered)}; "
        f"registered but missing: {sorted(registered - on_disk)}"
    )
    for folder in registered:
        assert list((GOLDEN_DIR / folder).glob("*.test.json")), f"no *.test.json in golden/{folder}"


@pytest.mark.golden
@pytest.mark.parametrize(
    "folder, agent_name", GOLDEN_SUITES, ids=[folder for folder, _ in GOLDEN_SUITES]
)
def test_golden(folder, agent_name):
    if not _HAS_CREDENTIALS:
        # CI sets REQUIRE_GOLDEN=1 so a missing key fails the build instead of skipping.
        if os.getenv("REQUIRE_GOLDEN") == "1":
            pytest.fail("GOOGLE_API_KEY is not set but REQUIRE_GOLDEN=1")
        pytest.skip("GOOGLE_API_KEY not set (put it in simple_agent/.env)")

    # ADK appends to an existing CSV, so start each suite with a fresh file.
    csv_file = RESULTS_DIR / f"golden_{folder}.csv"
    csv_file.unlink(missing_ok=True)

    # Raises AssertionError listing the failed cases if any metric is below threshold.
    # Both result files are written before that, so they also exist for failed runs.
    asyncio.run(
        AgentEvaluator.evaluate(
            agent_module=AGENT_MODULE,
            agent_name=agent_name,
            eval_dataset_file_path_or_dir=str(GOLDEN_DIR / folder),
            num_runs=int(os.getenv("GOLDEN_NUM_RUNS", "1")),
            output_file=str(csv_file),
            # Writes <agents_dir>/<app_name>/.adk/eval_history/, the folder adk web reads.
            app_name=AGENT_MODULE,
            eval_set_results_manager=LocalEvalSetResultsManager(agents_dir=str(PROJECT_ROOT)),
        )
    )
