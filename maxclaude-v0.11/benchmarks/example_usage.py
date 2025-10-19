#!/usr/bin/env python3
"""
Example usage of the MaxClaude Benchmark Runner.

This demonstrates how to use the runner programmatically.
"""

import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.runner import BenchmarkRunner


def example_single_scenario():
    """Example: Run a single scenario once."""
    print("="*80)
    print("Example 1: Run Single Scenario")
    print("="*80)

    runner = BenchmarkRunner()

    # NOTE: This would actually run Claude Code - commented out for demo
    # result = runner.run_scenario(
    #     scenario_id="s01",
    #     config="baseline",
    #     run_number=1
    # )
    #
    # print(f"Success: {result['success']}")
    # print(f"Duration: {result['execution']['duration_seconds']:.1f}s")
    # print(f"Tokens: {result['tokens']['total']:,}")

    print("(Commented out - would run Claude Code)")


def example_baseline_subset():
    """Example: Run baseline on a few scenarios."""
    print("\n" + "="*80)
    print("Example 2: Run Baseline on Subset")
    print("="*80)

    runner = BenchmarkRunner()

    # NOTE: This would actually run Claude Code - commented out for demo
    # results = runner.run_baseline(
    #     repetitions=2,
    #     scenario_filter=["s01", "s02_fix_bug", "s03_add_logging"]
    # )
    #
    # for result in results:
    #     print(f"{result['scenario_id']}: {result['success']}")

    print("(Commented out - would run Claude Code on 3 scenarios x 2 reps = 6 runs)")


def example_compare_configs():
    """Example: Run the same scenario in both configs for comparison."""
    print("\n" + "="*80)
    print("Example 3: Compare Baseline vs MaxClaude")
    print("="*80)

    runner = BenchmarkRunner()

    # NOTE: This would actually run Claude Code - commented out for demo
    # baseline = runner.run_scenario(
    #     scenario_id="s01",
    #     config="baseline",
    #     run_number=1
    # )
    #
    # maxclaude = runner.run_scenario(
    #     scenario_id="s01",
    #     config="maxclaude",
    #     run_number=1
    # )
    #
    # print(f"Baseline tokens:   {baseline['tokens']['total']:,}")
    # print(f"MaxClaude tokens:  {maxclaude['tokens']['total']:,}")
    # print(f"Reduction:         {(1 - maxclaude['tokens']['total'] / baseline['tokens']['total']) * 100:.1f}%")

    print("(Commented out - would compare token usage between configs)")


def example_inspect_scenarios():
    """Example: Inspect available scenarios."""
    print("\n" + "="*80)
    print("Example 4: Inspect Available Scenarios")
    print("="*80)

    runner = BenchmarkRunner()

    print(f"\nTotal scenarios: {len(runner.scenarios)}\n")

    # Show simple scenarios
    print("SIMPLE SCENARIOS:")
    for key, scenario in runner.scenarios.items():
        if scenario.get("category") == "simple":
            print(f"  {scenario['id']:4} - {scenario['name']}")
            print(f"         Estimated: {scenario['estimated_duration_min']} min")

    # Show complex scenarios
    print("\nCOMPLEX SCENARIOS:")
    for key, scenario in runner.scenarios.items():
        if scenario.get("category") == "complex":
            print(f"  {scenario['id']:4} - {scenario['name']}")
            print(f"         Estimated: {scenario['estimated_duration_min']} min")


def example_dry_run():
    """Example: Dry run to see what would be executed."""
    print("\n" + "="*80)
    print("Example 5: Dry Run Planning")
    print("="*80)

    runner = BenchmarkRunner()

    config = "baseline"
    repetitions = 3
    scenarios = ["s01", "s02_fix_bug", "s03_add_logging"]

    print(f"\nConfiguration: {config}")
    print(f"Scenarios to run: {len(scenarios)}")
    print(f"Repetitions: {repetitions}")
    print(f"Total runs: {len(scenarios) * repetitions}")

    total_est_time = 0
    for scenario_id in scenarios:
        scenario = runner._get_scenario(scenario_id)
        if scenario:
            est_min = scenario.get("estimated_duration_min", 5)
            total_est_time += est_min * repetitions
            print(f"\n  {scenario_id}: {scenario['name']}")
            print(f"    Category: {scenario['category']}")
            print(f"    Estimated: {est_min} min x {repetitions} reps = {est_min * repetitions} min")

    print(f"\nTotal estimated time: {total_est_time} minutes ({total_est_time/60:.1f} hours)")
    print(f"Results will be saved to: {runner.results_dir / config}")


def main():
    """Run all examples."""
    example_single_scenario()
    example_baseline_subset()
    example_compare_configs()
    example_inspect_scenarios()
    example_dry_run()

    print("\n" + "="*80)
    print("Examples complete!")
    print("="*80)
    print("\nTo actually run benchmarks, use:")
    print("  python -m runner.benchmark_runner baseline")
    print("  python -m runner.benchmark_runner maxclaude")
    print("  python -m runner.benchmark_runner both")


if __name__ == "__main__":
    main()
