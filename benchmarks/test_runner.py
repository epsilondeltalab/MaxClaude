#!/usr/bin/env python3
"""
Quick test script for benchmark runner.

Tests the runner infrastructure without actually running Claude Code.
"""

import sys
from pathlib import Path

# Fix Windows console encoding for Unicode
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.runner import BenchmarkRunner


def test_initialization():
    """Test that runner initializes correctly."""
    print("Testing runner initialization...")

    runner = BenchmarkRunner()

    assert runner.benchmark_dir.exists(), "Benchmark directory should exist"
    assert runner.scenarios_file.exists(), "Scenarios file should exist"
    assert len(runner.scenarios) > 0, "Should load scenarios"

    print(f"✓ Loaded {len(runner.scenarios)} scenarios")
    print(f"✓ Benchmark dir: {runner.benchmark_dir}")
    print(f"✓ Results dir: {runner.results_dir}")


def test_scenario_loading():
    """Test scenario loading and access."""
    print("\nTesting scenario loading...")

    runner = BenchmarkRunner()

    # Test getting scenarios
    scenarios_to_test = ["s01", "s02_fix_bug", "s05_feature_with_tests"]

    for scenario_id in scenarios_to_test:
        scenario = runner._get_scenario(scenario_id)
        if scenario:
            print(f"✓ Found scenario: {scenario_id} - {scenario['name']}")
        else:
            print(f"✗ Scenario not found: {scenario_id}")


def test_directory_structure():
    """Test that required directories exist or are created."""
    print("\nTesting directory structure...")

    runner = BenchmarkRunner()

    required_dirs = [
        runner.results_dir,
        runner.results_dir / "baseline",
        runner.results_dir / "maxclaude"
    ]

    for directory in required_dirs:
        if directory.exists():
            print(f"✓ Directory exists: {directory.name}")
        else:
            print(f"✗ Directory missing: {directory}")


def test_scenario_categories():
    """Display scenario categories and counts."""
    print("\nScenario Categories:")

    runner = BenchmarkRunner()

    categories = {}
    for key, scenario in runner.scenarios.items():
        category = scenario.get("category", "unknown")
        if category not in categories:
            categories[category] = []
        categories[category].append(scenario["name"])

    for category, scenarios in sorted(categories.items()):
        print(f"\n{category.upper()} ({len(scenarios)} scenarios):")
        for name in scenarios:
            print(f"  - {name}")


def test_token_parsing():
    """Test token usage parsing."""
    print("\nTesting token usage parsing...")

    runner = BenchmarkRunner()

    # Mock output with token usage
    mock_output = '''
    {"turn": 1, "usage": {"input_tokens": 1000, "output_tokens": 500}}
    {"turn": 2, "usage": {"input_tokens": 800, "output_tokens": 600}}
    {"turn": 3, "usage": {"input_tokens": 900, "output_tokens": 550}}
    '''

    tokens = runner._parse_token_usage(mock_output)

    print(f"✓ Total input tokens: {tokens['total_input']}")
    print(f"✓ Total output tokens: {tokens['total_output']}")
    print(f"✓ Total tokens: {tokens['total']}")
    print(f"✓ Estimated cost: ${tokens['cost_usd']:.4f}")
    print(f"✓ Turns tracked: {len(tokens['by_turn'])}")

    assert tokens['total_input'] == 2700, "Should sum input tokens"
    assert tokens['total_output'] == 1650, "Should sum output tokens"
    assert tokens['total'] == 4350, "Should sum all tokens"


def test_behavior_metrics():
    """Test behavior metrics collection."""
    print("\nTesting behavior metrics collection...")

    runner = BenchmarkRunner()

    # Mock output with tool calls
    mock_output = '''
    {"name": "Read", "file_path": "test.py"}
    {"name": "Read", "file_path": "test2.py"}
    {"name": "Write", "file_path": "output.py"}
    {"name": "Edit", "file_path": "test.py"}
    {"name": "Bash", "command": "pytest"}
    '''

    metrics = runner._collect_behavior_metrics(mock_output, Path("."))

    print(f"✓ Files read: {metrics['files_read']}")
    print(f"✓ Files written: {metrics['files_written']}")
    print(f"✓ Tool calls: {metrics['tool_calls']}")

    assert metrics['files_read'] == 2, "Should count Read calls"
    assert metrics['files_written'] == 1, "Should count Write calls"


def main():
    """Run all tests."""
    print("="*80)
    print("MaxClaude Benchmark Runner - Test Suite")
    print("="*80)

    try:
        test_initialization()
        test_scenario_loading()
        test_directory_structure()
        test_scenario_categories()
        test_token_parsing()
        test_behavior_metrics()

        print("\n" + "="*80)
        print("All tests passed!")
        print("="*80)

    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return 1

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
