"""The workflow's commit step, run exactly as written in monthly-build.yml, commits and pushes a new snapshot aggregate.

The cohort-survival dataset depends on every month's aggregate reaching the repository, and a live run has only ever
committed unchanged state. This runs the step's script in a throwaway repository with a local bare remote.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "monthly-build.yml"
STEP = "Commit snapshot aggregate and state"
SNAPSHOT_EXPRESSION = "${{ steps.pipeline.outputs.snapshot }}"
BASH = shutil.which("bash")

# On Windows only Git Bash runs the script the way the Linux runner does.
pytestmark = pytest.mark.skipif(BASH is None or shutil.which("git") is None or (os.name == "nt" and "Git" not in BASH),
                                reason="needs git and a POSIX bash")


def step_script(name: str) -> str:
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == f"- name: {name}")
    run = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
    indent = len(lines[run + 1]) - len(lines[run + 1].lstrip())
    body = []
    for line in lines[run + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) < indent:
            break
        body.append(line[indent:])
    return "\n".join(body) + "\n"


def test_commit_step_pushes_a_new_snapshot_aggregate_and_skips_when_nothing_changed(tmp_path):
    config = tmp_path / "gitconfig"
    config.write_text("", encoding="utf-8")
    env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}
    remote, work = tmp_path / "remote.git", tmp_path / "work"

    def git(*args: str, cwd: Path = work) -> str:
        return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True).stdout

    def run_step(script: str) -> subprocess.CompletedProcess:
        return subprocess.run([BASH, "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
                              cwd=work, env=env, capture_output=True, text=True)

    git("init", "--bare", str(remote), cwd=tmp_path)
    git("clone", str(remote), str(work), cwd=tmp_path)
    (work / "data" / "snapshots").mkdir(parents=True)
    (work / "data" / "state").mkdir()
    (work / "data" / "first_read").mkdir()
    (work / "data" / "snapshots" / "2026-08.parquet").write_bytes(b"first month")
    (work / "data" / "first_read" / "2026-08.parquet").write_bytes(b"first read of the first month")
    (work / "data" / "state" / "last_good.json").write_text('{"latest_snapshot": "2026-08-31"}\n', encoding="utf-8")
    git("add", "-A")
    git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "initial")
    git("push", "-q", "-u", "origin", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()

    script = step_script(STEP)
    assert SNAPSHOT_EXPRESSION in script and "git push" in script
    script = script.replace(SNAPSHOT_EXPRESSION, "2026-09")

    # What a built run leaves behind: a new month's aggregate and rewritten state.
    (work / "data" / "snapshots" / "2026-09.parquet").write_bytes(b"second month")
    (work / "data" / "first_read" / "2026-09.parquet").write_bytes(b"first read of the second month")
    (work / "data" / "state" / "last_good.json").write_text('{"latest_snapshot": "2026-09-30"}\n', encoding="utf-8")
    first = run_step(script)
    assert first.returncode == 0, first.stderr
    pushed = git("log", "-1", "--name-status", "--format=%s", branch, cwd=remote)
    assert pushed.splitlines()[0] == "Snapshot 2026-09 [skip ci]"
    assert "A\tdata/snapshots/2026-09.parquet" in pushed
    assert "A\tdata/first_read/2026-09.parquet" in pushed
    assert "M\tdata/state/last_good.json" in pushed
    assert git("show", f"{branch}:data/snapshots/2026-08.parquet", cwd=remote) == "first month"
    assert git("show", f"{branch}:data/first_read/2026-08.parquet", cwd=remote) == "first read of the first month"

    commits = git("rev-list", "--count", branch, cwd=remote)
    second = run_step(script)
    assert second.returncode == 0, second.stderr
    assert "Nothing new to commit." in second.stdout
    assert git("rev-list", "--count", branch, cwd=remote) == commits


def test_a_run_that_builds_nothing_cannot_start_a_deploy():
    """The build is tried on many days and a skip is a success, so a deploy that followed every successful run would
    deploy the site on each of them. Only the build's own `built` output starts one."""
    assert "  workflow_run:" not in (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    assert "      built: ${{ steps.pipeline.outputs.built }}" in lines
    job = lines[lines.index("  deploy:"):]
    assert "    needs: build" in job
    assert "    if: needs.build.outputs.built == 'true' && github.ref == 'refs/heads/main'" in job


def test_the_tests_and_the_build_run_only_after_the_check_says_a_month_is_due():
    """A run that builds nothing takes seconds (D-181): the check comes first, and the tests and the build step are
    each gated on its `due`. Neither may run ungated, or a skip costs the eight-minute suite again; the build may not
    run without the tests before it."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    names = [line.strip()[len("- name: "):] for line in lines if line.strip().startswith("- name: ")]
    check, tests, build = (names.index(n) for n in ("Is a month due", "Contract, guardrail and invariant tests",
                                                    "Check source; pull and build if it changed"))
    assert check < tests < build
    for name in ("Contract, guardrail and invariant tests", "Check source; pull and build if it changed"):
        start = lines.index(f"      - name: {name}")
        step = lines[start + 1:next(i for i in range(start + 1, len(lines)) if lines[i].startswith("      - name: "))]
        assert "        if: steps.check.outputs.due == 'true'" in step, name
    # The gate reads the check by its id; a forced run must reach the check, or it is never due; an archive-only run
    # builds nothing and takes its month from the check.
    start = lines.index("      - name: Is a month due")
    check_step = lines[start + 1:start + 4]
    assert "        id: check" in check_step
    assert any("python -m pipeline run --check-only" in line and "${{ inputs.force && '--force' || '' }}" in line
               for line in check_step)
    assert "      snapshot: ${{ steps.pipeline.outputs.snapshot || steps.check.outputs.snapshot }}" in lines


def test_the_schedule_reaches_the_missed_month_alarm_day():
    """The alarm fails a run that builds nothing from `schedule.missed_month_alarm_day`; a schedule that stops before
    that day would keep it silent for good (D-070, D-181)."""
    import json
    import re

    alarm_day = json.loads((WORKFLOW.parents[2] / "config" / "pipeline.json").read_text(encoding="utf-8"))["schedule"][
        "missed_month_alarm_day"]
    crons = [re.search(r'cron: "([^"]+)"', line).group(1) for line in WORKFLOW.read_text(encoding="utf-8").splitlines()
             if "- cron:" in line]
    assert len(crons) == 1
    days = crons[0].split()[2]
    last = 31 if days == "*" else max(int(part.split("-")[-1]) for part in days.split(","))
    assert last >= alarm_day, f"the schedule stops on day {last}, before the alarm day {alarm_day}"


def test_the_cloudflare_secrets_are_read_only_by_a_job_that_names_the_main_only_environment():
    """The secrets live in an environment only main can use. A job reads an environment's secrets only if it names
    the environment, so the upload job must name it and nothing else may refer to the secrets."""
    lines = (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()
    start = lines.index("  upload:")
    before, upload = lines[:start], lines[start:]
    assert not [line for line in before if "secrets." in line]
    assert [line for line in upload if "secrets.CLOUDFLARE_API_TOKEN" in line]
    assert "    environment: production" in upload
    assert "    if: needs.build.outputs.upload == 'true' && github.ref == 'refs/heads/main'" in upload
    # The site's dependencies are installed by the build job only.
    assert "        run: npm ci --ignore-scripts --no-audit --no-fund" in before
    assert not [line for line in upload if "npm ci" in line and ".github/deploy" not in line]


def test_the_checks_workflow_never_leaves_its_token_in_the_checkout():
    """Checks runs the pull request's own code, and pushes nothing, so its checkout does not keep the credentials."""
    lines = (WORKFLOW.parent / "checks.yml").read_text(encoding="utf-8").splitlines()
    checkouts = [i for i, line in enumerate(lines) if line.strip().startswith("uses: actions/checkout@")]
    assert checkouts
    for start in checkouts:
        step = []
        for line in lines[start + 1:]:
            if line.strip().startswith("- name:"):
                break
            step.append(line.strip())
        assert "persist-credentials: false" in step
    assert "contents: read" in [line.strip() for line in lines]


def test_the_deploy_checks_the_public_build_output_before_anything_is_handed_on():
    """D-099: an internal page left in dist/, or a script no page reaches, fails the build job. The check runs after the
    build and before the site is handed to the upload job, and the workflow reruns when the check itself changes."""
    lines = [line.strip() for line in (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()]
    assert "node scripts/check-public-build.mjs" in lines
    assert lines.index("npx astro build") < lines.index("node scripts/check-public-build.mjs")
    assert lines.index("node scripts/check-public-build.mjs") < lines.index("- name: Hand the built site to the upload job")
    assert '- "scripts/check-public-build.mjs"' in lines


def test_the_public_build_refuses_a_link_to_an_internal_page_however_it_is_quoted(tmp_path):
    lines = (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()
    check = next(line.strip() for line in lines if line.strip().startswith("if grep -rlE '"))
    pattern = check.split("'")[1]
    cases = {
        "double.html": '<a href="/status">',
        "single.html": "<a href='/sense-check'>",
        "template.js": "`/status/${id}`",
        "query.js": 'fetch("/sense-check?x=1")',
        "relative.html": '<a href="./status">',
        "bare.js": "/status",
    }
    # Another site's address with the same word in it is not a link to an internal page: an event's source link can
    # hold one, and it must not stop the deploy.
    harmless = {
        "other.html": '<a href="/statuses"><a href="/status-page"><a href="/build">',
        "data.js": "/data/stats.json",
        "elsewhere.json": '{"source_url": "https://example.invalid/someone/status/123"}',
        "host.json": '{"source_url": "https://status.example.invalid/"}',
        "segment.json": '{"source_url": "https://example.invalid/status"}',
    }
    for name, text in {**cases, **harmless}.items():
        (tmp_path / name).write_text(text + "\n", encoding="utf-8")
    found = subprocess.run([BASH, "--noprofile", "--norc", "-c", f"grep -rlE '{pattern}' ."],
                           cwd=tmp_path, capture_output=True, text=True).stdout.split()
    assert sorted(Path(f).name for f in found) == sorted(cases)


def test_the_newest_cube_and_the_earlier_ones_read_every_page_of_releases():
    """D-146: both steps that read the releases read every page, so a release past the first hundred is neither missed as
    the newest nor dropped as a kept snapshot; the newest is sorted once every page is read. The host's limits are checked by
    the public-build check, and the workflow reruns when they change."""
    lines = [line.strip() for line in (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()]
    reads = [line for line in lines if "releases?per_page=" in line]
    assert len(reads) == 2 and all("--paginate" in line for line in reads), reads
    newest = lines[lines.index("- name: The newest cube"):lines.index("- name: The earlier snapshots")]
    assert "tag=$(printf '%s\\n' $tags | sort | tail -n 1)" in newest
    assert '- "scripts/host-limits.mjs"' in lines


def test_a_rerun_of_the_whole_deploy_replaces_the_site_artifact():
    lines = [line.strip() for line in (WORKFLOW.parent / "deploy.yml").read_text(encoding="utf-8").splitlines()]
    step = lines[lines.index("name: site"):]
    assert "overwrite: true" in step[:6]


def test_the_checks_workflow_fails_a_pull_request_over_the_first_chart_time():
    """The owner's rule is that the canvas's first chart must not get slower than its limit. The step that times it must therefore
    fail the job (no --warn-only, no continue-on-error, a time limit of its own); only the step that fetches the browser may be forgiven,
    so that a download that fails does not fail the job."""
    lines = (WORKFLOW.parent / "checks.yml").read_text(encoding="utf8").splitlines()

    def step(name):
        start = next(i for i, line in enumerate(lines) if line.strip() == f"- name: {name}")
        end = next((i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("- name:")), len(lines))
        return [line.strip() for line in lines[start:end]]

    timed = step("First chart time")
    assert not any("--warn-only" in line for line in timed)
    assert "continue-on-error: true" not in timed
    assert any(line.startswith("timeout-minutes:") for line in timed)
    assert "set -o pipefail" in timed
    assert any("check-first-load.mjs" in line for line in timed)
    assert "continue-on-error: true" in step("Browser for the first-chart timing")
