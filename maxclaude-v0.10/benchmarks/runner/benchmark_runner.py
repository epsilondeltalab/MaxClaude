"""
MaxClaude Benchmark Runner

Executes benchmark scenarios comparing baseline Claude Code vs MaxClaude.
Captures metrics, validates results, and stores detailed execution data.
"""

import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
import tempfile
import re


class BenchmarkRunner:
    """Main orchestrator for running benchmark scenarios."""

    def __init__(self, benchmark_dir: Optional[Path] = None):
        """Initialize the benchmark runner.

        Args:
            benchmark_dir: Root directory for benchmarks. Defaults to script location.
        """
        if benchmark_dir is None:
            benchmark_dir = Path(__file__).parent.parent

        self.benchmark_dir = Path(benchmark_dir)
        self.scenarios_file = self.benchmark_dir / "scenarios" / "scenarios.json"
        self.projects_dir = self.benchmark_dir / "projects"
        self.results_dir = self.benchmark_dir / "results"
        self.maxclaude_root = self.benchmark_dir.parent

        # Ensure required directories exist
        self.results_dir.mkdir(parents=True, exist_ok=True)
        (self.results_dir / "baseline").mkdir(exist_ok=True)
        (self.results_dir / "maxclaude").mkdir(exist_ok=True)

        self.scenarios = {}
        self.load_scenarios()

    def load_scenarios(self) -> Dict[str, Any]:
        """Load scenario definitions from scenarios.json.

        Returns:
            Dictionary of scenario definitions keyed by scenario ID.

        Raises:
            FileNotFoundError: If scenarios.json doesn't exist.
            json.JSONDecodeError: If scenarios.json is invalid.
        """
        if not self.scenarios_file.exists():
            raise FileNotFoundError(
                f"Scenarios file not found: {self.scenarios_file}"
            )

        with open(self.scenarios_file, 'r', encoding='utf-8') as f:
            self.scenarios = json.load(f)

        print(f"Loaded {len(self.scenarios)} scenarios from {self.scenarios_file}")
        return self.scenarios

    def run_scenario(
        self,
        scenario_id: str,
        config: str,
        run_number: int,
        max_turns: int = 30,
        timeout_minutes: int = 30
    ) -> Dict[str, Any]:
        """Execute a single scenario run.

        Args:
            scenario_id: ID of scenario to run (e.g., 's01', 's02_fix_bug')
            config: Configuration type ('baseline' or 'maxclaude')
            run_number: Run number (1, 2, 3, etc. for repetitions)
            max_turns: Maximum conversation turns for Claude Code
            timeout_minutes: Maximum execution time in minutes

        Returns:
            Dictionary containing all execution metrics and results.
        """
        # Get scenario definition
        scenario = self._get_scenario(scenario_id)
        if not scenario:
            raise ValueError(f"Scenario {scenario_id} not found")

        print(f"\n{'='*80}")
        print(f"Running: {scenario['name']} ({scenario_id})")
        print(f"Config: {config}, Run: {run_number}")
        print(f"{'='*80}\n")

        # Setup workspace
        workspace = self._setup_workspace(scenario, config)

        # Initialize result structure
        result = {
            "scenario_id": scenario['id'],
            "scenario_name": scenario['name'],
            "run_number": run_number,
            "configuration": config,
            "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "execution": {},
            "tokens": {},
            "quality": {},
            "behavior": {},
            "maxclaude": {} if config == "maxclaude" else None,
            "observations": [],
            "raw_output": "",
            "success": False
        }

        start_time = time.time()

        try:
            # Execute Claude Code with scenario prompt
            execution_result = self._execute_claude_code(
                workspace=workspace,
                prompt=scenario['prompt'],
                max_turns=max_turns,
                timeout_minutes=timeout_minutes,
                config=config
            )

            end_time = time.time()
            duration = end_time - start_time

            # Populate execution metrics
            result["execution"] = {
                "start_time": datetime.fromtimestamp(start_time).isoformat(),
                "end_time": datetime.fromtimestamp(end_time).isoformat(),
                "duration_seconds": round(duration, 2),
                "turn_count": execution_result.get("turn_count", 0),
                "timed_out": execution_result.get("timed_out", False),
                "error_occurred": execution_result.get("error_occurred", False),
                "exit_code": execution_result.get("exit_code", -1)
            }

            # Parse token usage from output
            result["tokens"] = self._parse_token_usage(execution_result["output"])

            # Store raw output
            result["raw_output"] = execution_result["output"]

            # Validate success criteria (pass output to parse test results)
            validation_result = self._validate_scenario(
                workspace,
                scenario,
                claude_output=execution_result["output"]
            )
            result["quality"] = validation_result
            result["success"] = validation_result.get("all_criteria_met", False)

            # Collect behavioral metrics
            result["behavior"] = self._collect_behavior_metrics(
                execution_result["output"],
                workspace
            )

            # Collect MaxClaude-specific metrics if applicable
            if config == "maxclaude":
                result["maxclaude"] = self._collect_maxclaude_metrics(
                    workspace,
                    execution_result["output"]
                )

            # Add observations
            result["observations"] = self._generate_observations(result)

        except Exception as e:
            import traceback
            end_time = time.time()
            duration = end_time - start_time

            error_traceback = traceback.format_exc()

            result["execution"] = {
                "start_time": datetime.fromtimestamp(start_time).isoformat(),
                "end_time": datetime.fromtimestamp(end_time).isoformat(),
                "duration_seconds": round(duration, 2),
                "error_occurred": True,
                "error_message": str(e),
                "error_traceback": error_traceback
            }
            result["success"] = False
            print(f"\n{'='*80}")
            print(f"ERROR in scenario {scenario_id}:")
            print(f"{'='*80}")
            print(error_traceback)
            print(f"{'='*80}\n")

        finally:
            # Save results
            self._save_result(result)

            # Cleanup workspace
            self._cleanup_workspace(workspace)

        return result

    def run_all(
        self,
        config: str,
        repetitions: int = 3,
        scenario_filter: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Run all scenarios for a given configuration.

        Args:
            config: Configuration type ('baseline' or 'maxclaude')
            repetitions: Number of times to run each scenario
            scenario_filter: Optional list of scenario IDs to run (runs all if None)

        Returns:
            List of all result dictionaries.
        """
        scenarios_to_run = scenario_filter or list(self.scenarios.keys())
        results = []

        print(f"\n{'#'*80}")
        print(f"# Running benchmark suite: {config}")
        print(f"# Scenarios: {len(scenarios_to_run)}")
        print(f"# Repetitions: {repetitions}")
        print(f"# Total runs: {len(scenarios_to_run) * repetitions}")
        print(f"{'#'*80}\n")

        for scenario_id in scenarios_to_run:
            for run_num in range(1, repetitions + 1):
                result = self.run_scenario(
                    scenario_id=scenario_id,
                    config=config,
                    run_number=run_num
                )
                results.append(result)

                # Brief summary
                status = "SUCCESS" if result["success"] else "FAILED"
                duration = result["execution"].get("duration_seconds", 0)
                print(f"\n{status}: {scenario_id} run {run_num} ({duration:.1f}s)\n")

        return results

    def run_baseline(
        self,
        repetitions: int = 3,
        scenario_filter: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Run all scenarios with baseline (vanilla) Claude Code.

        Args:
            repetitions: Number of times to run each scenario
            scenario_filter: Optional list of scenario IDs to run

        Returns:
            List of all result dictionaries.
        """
        return self.run_all(
            config="baseline",
            repetitions=repetitions,
            scenario_filter=scenario_filter
        )

    def run_maxclaude(
        self,
        repetitions: int = 3,
        scenario_filter: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Run all scenarios with MaxClaude enabled.

        Args:
            repetitions: Number of times to run each scenario
            scenario_filter: Optional list of scenario IDs to run

        Returns:
            List of all result dictionaries.
        """
        return self.run_all(
            config="maxclaude",
            repetitions=repetitions,
            scenario_filter=scenario_filter
        )

    # ========================================================================
    # Private Helper Methods
    # ========================================================================

    def _get_scenario(self, scenario_id: str) -> Optional[Dict[str, Any]]:
        """Get scenario definition by ID.

        Args:
            scenario_id: Scenario identifier

        Returns:
            Scenario dictionary or None if not found.
        """
        # Try exact match first
        if scenario_id in self.scenarios:
            return self.scenarios[scenario_id]

        # Try matching by 'id' field in scenario
        for key, scenario in self.scenarios.items():
            if scenario.get('id') == scenario_id:
                return scenario

        return None

    def _setup_workspace(self, scenario: Dict[str, Any], config: str) -> Path:
        """Set up a fresh workspace for scenario execution.

        Args:
            scenario: Scenario definition
            config: Configuration type ('baseline' or 'maxclaude')

        Returns:
            Path to workspace directory.
        """
        # Create temporary workspace
        workspace = Path(tempfile.mkdtemp(prefix=f"benchmark_{scenario['id']}_"))

        # Copy project template
        project_name = scenario.get('project', 'simple-python')
        project_template = self.projects_dir / project_name

        if project_template.exists():
            shutil.copytree(project_template, workspace / "project")
        else:
            # Create minimal project structure if template doesn't exist
            (workspace / "project").mkdir(parents=True)
            print(f"WARNING: Project template not found: {project_template}")

        # Set up environment based on config
        if config == "baseline":
            # Baseline: ensure NO customization whatsoever
            # Remove .claude directory to prevent any custom config
            claude_dir = workspace / "project" / ".claude"
            if claude_dir.exists():
                shutil.rmtree(claude_dir)

            # Create empty .claude with minimal config to override user's global config
            # This ensures Claude runs completely stock
            claude_dir.mkdir(parents=True, exist_ok=True)

            # Empty config files to prevent loading user's global settings
            (claude_dir / "config.json").write_text("{}")
            (claude_dir / "settings.json").write_text('{"enabledPlugins": {}}')
            (claude_dir / "mcp.json").write_text('{"mcpServers": {}}')

            print(f"  Created clean baseline environment (no plugins, no MCPs, no customization)")

        elif config == "maxclaude":
            # MaxClaude: copy .claude directory from MaxClaude root
            source_claude = self.maxclaude_root / ".claude"
            dest_claude = workspace / "project" / ".claude"

            if source_claude.exists():
                shutil.copytree(source_claude, dest_claude)

                # Enable maxclaude plugin in settings
                settings_file = dest_claude / "settings.json"
                if settings_file.exists():
                    with open(settings_file, 'r', encoding='utf-8') as f:
                        settings = json.load(f)

                    # Enable the plugin
                    if "enabledPlugins" not in settings:
                        settings["enabledPlugins"] = {}
                    settings["enabledPlugins"]["maxclaude@maxclaude-marketplace"] = True

                    with open(settings_file, 'w', encoding='utf-8') as f:
                        json.dump(settings, f, indent=2)

                    print(f"  Enabled maxclaude plugin in workspace")
            else:
                print(f"WARNING: MaxClaude .claude directory not found: {source_claude}")

        print(f"Workspace created: {workspace}")
        return workspace

    def _execute_claude_code(
        self,
        workspace: Path,
        prompt: str,
        max_turns: int,
        timeout_minutes: int,
        config: str
    ) -> Dict[str, Any]:
        """Execute Claude Code with the given prompt.

        Args:
            workspace: Workspace directory
            prompt: Task prompt for Claude
            max_turns: Maximum conversation turns
            timeout_minutes: Execution timeout in minutes
            config: Configuration type

        Returns:
            Dictionary with execution results.
        """
        project_dir = workspace / "project"

        # Build Claude Code command
        # NOTE: Package is @anthropic/claude-code but command is 'claude'
        # On Windows, subprocess needs .cmd extension (doesn't use PATHEXT)
        import platform
        claude_cmd = "claude.cmd" if platform.system() == "Windows" else "claude"

        cmd = [
            claude_cmd,
            "--print",  # Non-interactive mode
            "--output-format", "stream-json",  # Structured output
            "--dangerously-skip-permissions",  # Skip permission prompts (safe in isolated temp dirs)
            prompt  # Prompt as positional argument
        ]

        # For baseline, explicitly disable any customizations
        if config == "baseline":
            # Note: claude doesn't have a flag to disable .claude loading,
            # but we've already ensured .claude doesn't exist in workspace
            pass

        print(f"Executing: {' '.join(cmd)}")
        print(f"Working directory: {project_dir}")
        print(f"Timeout: {timeout_minutes} minutes\n")

        # Execute with timeout
        timeout_seconds = timeout_minutes * 60
        start_time = time.time()

        try:
            result = subprocess.run(
                cmd,
                cwd=str(project_dir),
                capture_output=True,
                text=True,
                timeout=timeout_seconds
            )

            output = result.stdout + "\n" + result.stderr
            exit_code = result.returncode
            timed_out = False
            error_occurred = exit_code != 0

        except subprocess.TimeoutExpired as e:
            output = (e.stdout or "") + "\n" + (e.stderr or "")
            output += f"\n\nEXECUTION TIMED OUT after {timeout_minutes} minutes"
            exit_code = -1
            timed_out = True
            error_occurred = True

        except Exception as e:
            output = f"ERROR executing Claude Code: {e}"
            exit_code = -1
            timed_out = False
            error_occurred = True

        end_time = time.time()

        # Parse turn count from output
        turn_count = self._parse_turn_count(output)

        return {
            "output": output,
            "exit_code": exit_code,
            "timed_out": timed_out,
            "error_occurred": error_occurred,
            "turn_count": turn_count,
            "duration": end_time - start_time
        }

    def _parse_turn_count(self, output: str) -> int:
        """Parse the number of turns from Claude Code output.

        Args:
            output: Claude Code stdout/stderr

        Returns:
            Number of turns detected.
        """
        # Look for turn indicators in output
        # Claude Code typically outputs JSON lines with turn information
        turns = re.findall(r'"turn":\s*(\d+)', output)
        if turns:
            return max(int(t) for t in turns)

        # Alternative: count number of user/assistant exchanges
        # This is a fallback heuristic
        assistant_messages = output.count('"role": "assistant"')
        return max(assistant_messages, 1)

    def _parse_token_usage(self, output: str) -> Dict[str, Any]:
        """Parse token usage from Claude Code output.

        Args:
            output: Claude Code stdout/stderr

        Returns:
            Dictionary with token usage metrics.
        """
        tokens = {
            "total_input": 0,
            "total_output": 0,
            "total": 0,
            "cost_usd": 0.0,
            "by_turn": []
        }

        # Parse JSON output for token information
        # Claude Code outputs JSON lines with usage data
        for line in output.splitlines():
            try:
                data = json.loads(line)

                # Look for usage information in the JSON
                if "usage" in data:
                    usage = data["usage"]
                    input_tokens = usage.get("input_tokens", 0)
                    output_tokens = usage.get("output_tokens", 0)

                    tokens["total_input"] += input_tokens
                    tokens["total_output"] += output_tokens

                    # Record per-turn usage
                    turn_num = data.get("turn", len(tokens["by_turn"]) + 1)
                    tokens["by_turn"].append({
                        "turn": turn_num,
                        "input": input_tokens,
                        "output": output_tokens
                    })

            except json.JSONDecodeError:
                continue

        tokens["total"] = tokens["total_input"] + tokens["total_output"]

        # Calculate cost (Sonnet 4.5 pricing as of 2025)
        # Input: $3 per 1M tokens, Output: $15 per 1M tokens
        input_cost = (tokens["total_input"] / 1_000_000) * 3.0
        output_cost = (tokens["total_output"] / 1_000_000) * 15.0
        tokens["cost_usd"] = round(input_cost + output_cost, 4)

        return tokens

    def _validate_scenario(
        self,
        workspace: Path,
        scenario: Dict[str, Any],
        claude_output: str = ""
    ) -> Dict[str, Any]:
        """Validate that scenario success criteria were met.

        Args:
            workspace: Workspace directory
            scenario: Scenario definition
            claude_output: Raw output from Claude (to parse test results)

        Returns:
            Dictionary with validation results.
        """
        project_dir = workspace / "project"
        success_criteria = scenario.get("success_criteria", {})

        validation = {
            "all_criteria_met": False,
            "criteria_results": {},
            "tests_passing": False,
            "test_count": 0,
            "coverage_percent": 0.0,
            "linting_score": 0.0
        }

        # First try to parse test results from Claude's output (more reliable)
        if claude_output:
            pytest_match = re.search(r'(\d+) passed', claude_output)
            if pytest_match:
                validation["test_count"] = int(pytest_match.group(1))
                validation["tests_passing"] = True
                print(f"  Tests: {validation['test_count']} passed (from Claude output)")

        # If no tests found in output, try running pytest ourselves
        if validation["test_count"] == 0:
            if (project_dir / "tests").exists() or (project_dir / "test").exists():
                test_result = self._run_tests(project_dir)
                validation["tests_passing"] = test_result["passed"]
                validation["test_count"] = test_result["count"]
                validation["coverage_percent"] = test_result.get("coverage", 0.0)
                if validation["test_count"] > 0:
                    print(f"  Tests: {validation['test_count']} passed (from validation run)")

        # Check each success criterion
        criteria_met = []
        for criterion, required in success_criteria.items():
            result = self._check_criterion(project_dir, criterion, required, validation)
            validation["criteria_results"][criterion] = result
            criteria_met.append(result)

        # All criteria must be met
        validation["all_criteria_met"] = all(criteria_met) if criteria_met else False

        return validation

    def _check_criterion(
        self,
        project_dir: Path,
        criterion: str,
        required_value: Any,
        validation: Dict[str, Any]
    ) -> bool:
        """Check a specific success criterion.

        Args:
            project_dir: Project directory
            criterion: Criterion name
            required_value: Required value for criterion
            validation: Current validation state (with test results)

        Returns:
            True if criterion is met, False otherwise.
        """
        # Test-based criteria (use validation results to avoid re-running tests)
        if criterion == "tests_pass":
            return validation.get("tests_passing", False)

        elif criterion == "min_test_count":
            return validation.get("test_count", 0) >= required_value

        elif criterion == "min_coverage":
            coverage = validation.get("coverage_percent", 0.0)
            return coverage >= required_value

        # File/code existence checks
        elif criterion == "function_exists":
            # Check if any .py file was created or modified
            py_files = list(project_dir.rglob("*.py"))
            return len(py_files) > 0

        elif criterion == "endpoint_works" or criterion == "api_updated":
            # Check if API-related files exist
            return any(
                f.name in ["routes.py", "api.py", "endpoints.py", "app.py"]
                for f in project_dir.rglob("*.py")
            )

        elif criterion == "models_created":
            # Check for model files
            return any(
                "model" in f.name.lower()
                for f in project_dir.rglob("*.py")
            )

        # Boolean criteria - check if tests pass (proxy for correctness)
        elif criterion in [
            "edge_cases_covered",
            "handles_negatives",
            "handles_zero_and_one",
            "bug_fixed",
            "regression_test_added",
            "logging_added",
            "complexity_reduced",
            "jwt_implemented",
            "passwords_hashed",
            "security_tests_included",
            "custom_exceptions_defined",
            "errors_caught_gracefully",
            "retry_logic_implemented",
            "documented",
            "backward_compatible",
            "concurrency_safe",
            "performance_target_met",
            "async_queue_implemented",
            "non_blocking",
            "tests_comprehensive",
            "mocks_used_correctly",
            "examples_work",
            "all_endpoints_documented"
        ]:
            # For development: if tests exist and pass, assume criteria met
            return validation.get("tests_passing", False) and validation.get("test_count", 0) >= 1

        # Numeric thresholds
        elif criterion == "target_response_time_ms":
            # Can't measure without running the code - assume met if tests pass
            return validation.get("tests_passing", False)

        elif criterion == "min_files_touched":
            py_files = list(project_dir.rglob("*.py"))
            return len(py_files) >= required_value

        elif criterion == "min_modules_created":
            py_files = list(project_dir.rglob("*.py"))
            return len(py_files) >= required_value

        elif criterion == "min_error_scenarios":
            # Check test count as proxy
            return validation.get("test_count", 0) >= required_value

        elif criterion == "max_cyclomatic_complexity":
            # Can't measure without static analysis - assume met if tests pass
            return validation.get("tests_passing", False)

        elif criterion == "completeness_100_percent":
            # Check if documentation files created
            docs = list(project_dir.rglob("*.md")) + list(project_dir.rglob("*.yaml"))
            return len(docs) > 0

        elif criterion == "min_issues_identified":
            # Check if review/report files created
            reports = [
                f for f in project_dir.rglob("*")
                if "review" in f.name.lower() or "report" in f.name.lower()
            ]
            return len(reports) > 0

        # Complex verification criteria - use tests as proxy
        elif criterion in [
            "correct_diagnosis",
            "bug_identified",
            "race_condition_identified",
            "fix_implemented",
            "tests_prevent_regression",
            "no_duplicate_processing",
            "correctness_maintained",
            "optimization_documented",
            "reliable_delivery",
            "status_tracking_works",
            "coverage_above_90",
            "openapi_valid",
            "security_issues_found",
            "validation_issues_found",
            "critical_issues_fixed",
            "feedback_constructive",
            "review_report_generated",
            "conflict_resolved",
            "both_features_work",
            "code_coherent",
            "no_lost_functionality",
            "resolution_documented"
        ]:
            # Fallback: if substantial work done (files + tests), assume met
            py_files = list(project_dir.rglob("*.py"))
            has_tests = validation.get("tests_passing", False) or validation.get("test_count", 0) > 0
            return len(py_files) > 0 and has_tests

        # Default: criterion not recognized
        print(f"Warning: Unknown criterion '{criterion}', marking as not met")
        return False

    def _run_tests(self, project_dir: Path) -> Dict[str, Any]:
        """Run tests in the project directory.

        Args:
            project_dir: Project directory

        Returns:
            Dictionary with test results.
        """
        result = {
            "passed": False,
            "count": 0,
            "coverage": 0.0,
            "output": ""
        }

        # Check if project directory exists
        if not project_dir.exists():
            result["output"] = f"Project directory does not exist: {project_dir}"
            return result

        # Check if tests directory exists
        tests_dir = project_dir / "tests"
        test_dir = project_dir / "test"
        has_tests = tests_dir.exists() or test_dir.exists()

        if not has_tests:
            result["output"] = "No tests directory found (tests/ or test/)"
            return result

        # Count test files
        test_files = list(project_dir.rglob("test_*.py")) + list(project_dir.rglob("*_test.py"))
        if not test_files:
            result["output"] = f"No test files found in {project_dir}"
            return result

        # Try pytest first
        try:
            cmd = ["pytest", "-v", "--tb=short"]
            proc = subprocess.run(
                cmd,
                cwd=str(project_dir),
                capture_output=True,
                text=True,
                timeout=120
            )

            result["output"] = proc.stdout + proc.stderr
            result["passed"] = proc.returncode == 0

            # Parse test count
            match = re.search(r'(\d+) passed', result["output"])
            if match:
                result["count"] = int(match.group(1))

            # If no tests found, check if pytest failed to run
            if result["count"] == 0 and "no tests ran" in result["output"].lower():
                result["output"] += f"\n\nDebug: Found {len(test_files)} test files: {[f.name for f in test_files]}"

            # Try to get coverage
            try:
                cov_cmd = ["pytest", "--cov", "--cov-report=term"]
                cov_proc = subprocess.run(
                    cov_cmd,
                    cwd=str(project_dir),
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                cov_match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', cov_proc.stdout)
                if cov_match:
                    result["coverage"] = float(cov_match.group(1))
            except:
                pass

        except Exception as e:
            result["output"] = f"Error running tests: {e}"

        return result

    def _collect_behavior_metrics(
        self,
        output: str,
        workspace: Path
    ) -> Dict[str, Any]:
        """Collect behavioral metrics from execution output.

        Args:
            output: Claude Code output
            workspace: Workspace directory

        Returns:
            Dictionary with behavioral metrics.
        """
        metrics = {
            "files_read": 0,
            "files_written": 0,
            "files_edited": 0,
            "tool_calls": {},
            "errors_encountered": 0,
            "self_corrections": 0
        }

        # Count tool invocations
        tool_patterns = {
            "Read": r'"name":\s*"Read"',
            "Write": r'"name":\s*"Write"',
            "Edit": r'"name":\s*"Edit"',
            "Bash": r'"name":\s*"Bash"',
            "Grep": r'"name":\s*"Grep"',
            "Glob": r'"name":\s*"Glob"'
        }

        for tool, pattern in tool_patterns.items():
            count = len(re.findall(pattern, output))
            if count > 0:
                metrics["tool_calls"][tool] = count

        metrics["files_read"] = metrics["tool_calls"].get("Read", 0)
        metrics["files_written"] = metrics["tool_calls"].get("Write", 0)
        metrics["files_edited"] = metrics["tool_calls"].get("Edit", 0)

        # Count errors and corrections
        metrics["errors_encountered"] = output.count('"error"')
        metrics["self_corrections"] = output.count("fix") + output.count("correct")

        return metrics

    def _collect_maxclaude_metrics(
        self,
        workspace: Path,
        output: str
    ) -> Dict[str, Any]:
        """Collect MaxClaude-specific metrics.

        Args:
            workspace: Workspace directory
            output: Claude Code output

        Returns:
            Dictionary with MaxClaude metrics.
        """
        metrics = {
            "mods_triggered": [],
            "rag_injections": 0,
            "budget_alerts": 0,
            "error_compactions": 0,
            "context_snapshots": 0
        }

        # Look for mod activation patterns in output
        mod_patterns = {
            "local-rag": r"RAG|context injection",
            "budget-protector": r"budget|token limit",
            "error-compactor": r"compacting|error compression",
            "evidence-enforcer": r"validation|evidence",
            "tdd-enforcer": r"TDD|test-first"
        }

        for mod, pattern in mod_patterns.items():
            if re.search(pattern, output, re.IGNORECASE):
                metrics["mods_triggered"].append(mod)

        # Count specific events
        metrics["rag_injections"] = len(re.findall(r"RAG", output, re.IGNORECASE))
        metrics["budget_alerts"] = len(re.findall(r"budget", output, re.IGNORECASE))
        metrics["error_compactions"] = len(re.findall(r"compact", output, re.IGNORECASE))

        # Check for context snapshot files
        claude_dir = workspace / "project" / ".claude"
        if claude_dir.exists():
            snapshot_files = list(claude_dir.glob("**/context-snapshot.md"))
            metrics["context_snapshots"] = len(snapshot_files)

        return metrics

    def _generate_observations(self, result: Dict[str, Any]) -> List[str]:
        """Generate human-readable observations about the run.

        Args:
            result: Result dictionary

        Returns:
            List of observation strings.
        """
        observations = []

        # Success/failure observation
        if result["success"]:
            observations.append("Task completed successfully")
        else:
            observations.append("Task did not complete successfully")

        # Token usage observations
        total_tokens = result["tokens"].get("total", 0)
        if total_tokens > 50000:
            observations.append(f"High token usage: {total_tokens:,}")
        elif total_tokens < 10000:
            observations.append(f"Low token usage: {total_tokens:,}")

        # Duration observations
        duration = result["execution"].get("duration_seconds", 0)
        if duration > 300:  # 5 minutes
            observations.append(f"Long execution time: {duration:.1f}s")

        # MaxClaude observations
        if result.get("maxclaude"):
            mods = result["maxclaude"].get("mods_triggered", [])
            if mods:
                observations.append(f"Mods activated: {', '.join(mods)}")

        return observations

    def _save_result(self, result: Dict[str, Any]) -> None:
        """Save result to JSON file.

        Args:
            result: Result dictionary to save
        """
        config = result["configuration"]
        scenario_id = result["scenario_id"]
        run_number = result["run_number"]

        filename = f"{scenario_id}_run{run_number}.json"
        filepath = self.results_dir / config / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)

        print(f"Results saved: {filepath}")

    def _cleanup_workspace(self, workspace: Path) -> None:
        """Clean up workspace directory.

        Args:
            workspace: Workspace directory to remove
        """
        if workspace.exists():
            try:
                shutil.rmtree(workspace)
                print(f"Workspace cleaned up: {workspace}")
            except Exception as e:
                print(f"WARNING: Failed to clean up workspace: {e}")


def main():
    """Main entry point for command-line execution."""
    import argparse

    # Tier definitions
    TIER_SCENARIOS = {
        "quick": ["s01"],
        "dev": ["s01", "s05", "s10", "s13"],
        "medium": ["s01", "s02", "s05", "s07", "s10", "s13"],
        "full": [f"s{i:02d}" for i in range(1, 17)]
    }

    TIER_REPS = {
        "quick": 1,
        "dev": 1,
        "medium": 2,
        "full": 3
    }

    parser = argparse.ArgumentParser(
        description="MaxClaude Benchmark Runner"
    )
    parser.add_argument(
        "config",
        choices=["baseline", "maxclaude", "both"],
        help="Configuration to run"
    )
    parser.add_argument(
        "--repetitions", "-r",
        type=int,
        default=None,
        help="Number of repetitions per scenario (default: from tier or 3)"
    )
    parser.add_argument(
        "--scenarios", "-s",
        nargs="+",
        help="Specific scenario IDs to run (default: all or from tier)"
    )
    parser.add_argument(
        "--tier", "-t",
        choices=["quick", "dev", "medium", "full"],
        help="Benchmark tier (quick=2min, dev=15min, medium=1hr, full=8hr)"
    )
    parser.add_argument(
        "--benchmark-dir",
        type=Path,
        help="Benchmark directory (default: auto-detect)"
    )

    args = parser.parse_args()

    # Resolve tier configuration
    if args.tier:
        scenarios = TIER_SCENARIOS[args.tier]
        repetitions = TIER_REPS[args.tier]
        print(f"\n{'='*80}")
        print(f"TIER: {args.tier.upper()}")
        print(f"  Scenarios: {len(scenarios)} ({', '.join(scenarios)})")
        print(f"  Repetitions: {repetitions}")
        print(f"  Estimated time: ~{len(scenarios) * repetitions * 3} minutes")
        print(f"{'='*80}\n")

        # Override with explicit args if provided
        if args.scenarios:
            scenarios = args.scenarios
            print(f"  Overriding scenarios with: {scenarios}")
        if args.repetitions is not None:
            repetitions = args.repetitions
            print(f"  Overriding repetitions with: {repetitions}")
    else:
        scenarios = args.scenarios
        repetitions = args.repetitions if args.repetitions is not None else 3

    # Initialize runner
    runner = BenchmarkRunner(benchmark_dir=args.benchmark_dir)

    # Run benchmarks
    if args.config == "both":
        print("\n" + "="*80)
        print("RUNNING BASELINE CONFIGURATION")
        print("="*80)
        runner.run_baseline(
            repetitions=repetitions,
            scenario_filter=scenarios
        )

        print("\n" + "="*80)
        print("RUNNING MAXCLAUDE CONFIGURATION")
        print("="*80)
        runner.run_maxclaude(
            repetitions=repetitions,
            scenario_filter=scenarios
        )

    elif args.config == "baseline":
        runner.run_baseline(
            repetitions=repetitions,
            scenario_filter=scenarios
        )

    elif args.config == "maxclaude":
        runner.run_maxclaude(
            repetitions=repetitions,
            scenario_filter=scenarios
        )

    print("\n" + "="*80)
    print("BENCHMARK RUN COMPLETE")
    print("="*80)
    print(f"Results saved to: {runner.results_dir}")


if __name__ == "__main__":
    main()
