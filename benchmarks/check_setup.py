#!/usr/bin/env python3
"""
Setup validation script for MaxClaude benchmarks.

Checks that all prerequisites are in place before running benchmarks.
"""

import sys
import os
import shutil
import subprocess
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_python_version():
    """Check Python version is 3.10+."""
    print("Checking Python version...")

    major, minor = sys.version_info[:2]
    if major >= 3 and minor >= 10:
        print(f"  ✓ Python {major}.{minor} (OK)")
        return True
    else:
        print(f"  ✗ Python {major}.{minor} (Need 3.10+)")
        return False


def check_claude_code():
    """Check that claude is installed and accessible."""
    print("\nChecking claude installation...")
    # NOTE: Package is @anthropic/claude but command is 'claude'

    if shutil.which("claude"):
        try:
            result = subprocess.run(
                ["claude", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            version = result.stdout.strip() or result.stderr.strip()
            print(f"  ✓ claude installed: {version}")
            return True
        except Exception as e:
            print(f"  ✗ claude found but error running: {e}")
            return False
    else:
        print("  ✗ claude not found in PATH")
        print("     Install: npm install -g @anthropic/claude")
        return False


def check_api_key():
    """Check that Anthropic API key is configured."""
    print("\nChecking Anthropic API key...")

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if api_key:
        masked_key = api_key[:8] + "..." + api_key[-4:]
        print(f"  ✓ ANTHROPIC_API_KEY set: {masked_key}")
        return True
    else:
        print("  ✗ ANTHROPIC_API_KEY not set")
        print("     Set: export ANTHROPIC_API_KEY=your-key-here")
        return False


def check_pytest():
    """Check that pytest is installed."""
    print("\nChecking pytest installation...")

    try:
        result = subprocess.run(
            ["pytest", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        version = result.stdout.strip()
        print(f"  ✓ pytest installed: {version.split()[0]}")
        return True
    except FileNotFoundError:
        print("  ✗ pytest not found")
        print("     Install: pip install pytest pytest-cov")
        return False
    except Exception as e:
        print(f"  ✗ Error checking pytest: {e}")
        return False


def check_benchmark_structure():
    """Check that benchmark directory structure is correct."""
    print("\nChecking benchmark directory structure...")

    benchmark_dir = Path(__file__).parent

    required_files = [
        "scenarios/scenarios.json",
        "runner/benchmark_runner.py",
        "runner/__init__.py"
    ]

    required_dirs = [
        "scenarios",
        "runner",
        "projects",
        "results"
    ]

    all_good = True

    for filepath in required_files:
        full_path = benchmark_dir / filepath
        if full_path.exists():
            print(f"  ✓ {filepath}")
        else:
            print(f"  ✗ {filepath} missing")
            all_good = False

    for dirname in required_dirs:
        full_path = benchmark_dir / dirname
        if full_path.exists() and full_path.is_dir():
            print(f"  ✓ {dirname}/")
        else:
            print(f"  ✗ {dirname}/ missing")
            all_good = False

    return all_good


def check_scenarios():
    """Check that scenarios.json is valid."""
    print("\nChecking scenarios.json...")

    try:
        from benchmarks.runner import BenchmarkRunner
        runner = BenchmarkRunner()

        scenario_count = len(runner.scenarios)
        print(f"  ✓ Loaded {scenario_count} scenarios")

        # Check categories
        categories = {}
        for key, scenario in runner.scenarios.items():
            cat = scenario.get("category", "unknown")
            categories[cat] = categories.get(cat, 0) + 1

        for cat, count in sorted(categories.items()):
            print(f"    - {cat}: {count} scenarios")

        return True

    except Exception as e:
        print(f"  ✗ Error loading scenarios: {e}")
        return False


def check_projects():
    """Check that project templates exist."""
    print("\nChecking project templates...")

    benchmark_dir = Path(__file__).parent
    projects_dir = benchmark_dir / "projects"

    if not projects_dir.exists():
        print("  ✗ projects/ directory missing")
        return False

    expected_projects = [
        "simple-python",
        "rest-api",
        "microservices"
    ]

    all_good = True
    for project in expected_projects:
        project_path = projects_dir / project
        if project_path.exists():
            # Count files
            files = list(project_path.rglob("*.py"))
            print(f"  ✓ {project}/ ({len(files)} Python files)")
        else:
            print(f"  ✗ {project}/ missing")
            all_good = False

    return all_good


def check_disk_space():
    """Check available disk space."""
    print("\nChecking disk space...")

    try:
        import shutil
        stat = shutil.disk_usage(Path(__file__).parent)

        free_gb = stat.free / (1024**3)
        print(f"  ✓ Free space: {free_gb:.1f} GB")

        if free_gb < 5:
            print("    ⚠ Warning: Less than 5GB free. Full benchmark suite may need 10GB+")
            return True  # Warning, not failure

        return True

    except Exception as e:
        print(f"  ✗ Error checking disk space: {e}")
        return False


def check_maxclaude_root():
    """Check that MaxClaude .claude directory exists."""
    print("\nChecking MaxClaude configuration...")

    benchmark_dir = Path(__file__).parent
    maxclaude_root = benchmark_dir.parent
    claude_dir = maxclaude_root / ".claude"

    if claude_dir.exists():
        # Count mods
        mods = list(claude_dir.glob("**/mod-*.py"))
        print(f"  ✓ .claude/ directory found: {len(mods)} mods")
        return True
    else:
        print("  ⚠ .claude/ directory not found in MaxClaude root")
        print("    MaxClaude configuration benchmarks will not work correctly")
        print(f"    Expected: {claude_dir}")
        return True  # Warning, not hard failure


def main():
    """Run all checks."""
    print("="*80)
    print("MaxClaude Benchmark Setup Validation")
    print("="*80)

    checks = [
        ("Python version", check_python_version),
        ("claude", check_claude_code),
        ("API key", check_api_key),
        ("pytest", check_pytest),
        ("Directory structure", check_benchmark_structure),
        ("Scenarios", check_scenarios),
        ("Project templates", check_projects),
        ("Disk space", check_disk_space),
        ("MaxClaude config", check_maxclaude_root)
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\nError in {name} check: {e}")
            results.append((name, False))

    print("\n" + "="*80)
    print("Summary")
    print("="*80)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    print(f"\n{passed}/{total} checks passed")

    if passed == total:
        print("\n✓ All checks passed! Ready to run benchmarks.")
        print("\nQuick start:")
        print("  python -m runner.benchmark_runner baseline -r 1 -s s01")
        return 0
    else:
        print("\n✗ Some checks failed. Fix issues before running benchmarks.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
