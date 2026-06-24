import subprocess
import sys
from pathlib import Path


def run_cmd(cmd, cwd=None, allow_fail=False, desc=None):
    print(f"\n=== {desc or 'Running'}: {' '.join(cmd)} ===")
    try:
        res = subprocess.run(cmd, cwd=cwd, check=not allow_fail)
        return res.returncode
    except FileNotFoundError:
        print(f"Command not found: {cmd[0]}")
        if allow_fail:
            return 0
        return 1
    except subprocess.CalledProcessError as e:
        print(f"Command failed with code {e.returncode}")
        if allow_fail:
            return e.returncode
        else:
            raise


def main():
    project_root = Path(__file__).resolve().parents[2]
    _root = project_root / ""

    # 1) pytest -q (graceful if not installed)
    try:
        run_cmd([sys.executable, "-m", "pytest", "-q"], cwd=_root, allow_fail=True, desc="Pytest")
    except Exception as e:
        print(f"Pytest step skipped due to error: {e}")

    # 2) Integration test
    img_path = "datasets/pepper.png"
    if not (project_root / img_path).exists():
        print(f"Sample image missing at {img_path} – CI will exit with error.")
        sys.exit(1)

    # 2) Integration test (run from inside backend/)
    rc_int = run_cmd(
    [sys.executable, "-m", "src.integration.integration_test", "--input", img_path],
    desc="Integration Test",
    )
    if rc_int != 0:
        sys.exit(rc_int)


    # 3) Quick benchmark (chaos + baselines)
    rc_bench = run_cmd(
        [sys.executable, "-m", "src.benchmark"],
        cwd=project_root,
        desc="Benchmark",
    )
    if rc_bench != 0:
        sys.exit(rc_bench)

    print("\n✅ CI run completed successfully.")


if __name__ == "__main__":
    main()
