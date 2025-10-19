"""Test Suite for Budget Protector - ModV1

Comprehensive tests covering:
- Unit tests for all components
- Integration tests for full flow
- Performance tests for overhead

Reference: TDD.md for complete test specifications
"""

import json
import time
import pytest
from pathlib import Path
from unittest.mock import patch

# Import mod components
from mod import (
    TokenCounter,
    ThresholdChecker,
    InterventionGenerator,
    LearningTracker,
    Mod
)


# ============================================================================
# Unit Tests - TokenCounter
# ============================================================================

class TestTokenCounter:
    """Test suite for TokenCounter component (TDD Section 1.1)"""

    def test_approximation_method(self):
        """Test 1.1.1: Approximation method calculates tokens correctly"""
        counter = TokenCounter(method='approximation')

        # ~1000 chars = ~250 tokens
        text = "a" * 1000
        token_count = counter.count_tokens(text)

        # Should be in reasonable range (200-300)
        assert 200 <= token_count <= 300

    def test_session_accumulation(self):
        """Test 1.1.2: Session tokens accumulate correctly"""
        counter = TokenCounter()

        # First message: ~1200 chars = ~300 tokens
        tokens1 = counter.add_message("First message " * 100)
        assert 250 <= tokens1 <= 350

        # Second message: ~1400 chars = ~350 tokens
        tokens2 = counter.add_message("Second message " * 100)

        # Total should be cumulative
        assert 600 <= tokens2 <= 750  # Allow for slight variation
        assert tokens2 == counter.get_session_total()

    def test_tiktoken_fallback(self):
        """Test 1.1.3: Falls back to approximation if tiktoken unavailable"""
        # Try to create with tiktoken, should fall back gracefully
        counter = TokenCounter(method='tiktoken')

        # Should work regardless (either tiktoken or approximation)
        text = "Hello world"
        count = counter.count_tokens(text)
        assert count > 0


# ============================================================================
# Unit Tests - ThresholdChecker
# ============================================================================

class TestThresholdChecker:
    """Test suite for ThresholdChecker component (TDD Section 1.2)"""

    def test_threshold_detection(self):
        """Test 1.2.1: Detects threshold crossings correctly"""
        checker = ThresholdChecker(thresholds=[35000, 40000], budget=50000)

        # Below threshold
        assert checker.check(30000) is None

        # Cross first threshold
        crossed = checker.check(36000)
        assert crossed == 35000

        # Don't repeat same threshold
        assert checker.check(37000) is None

        # Cross second threshold
        crossed2 = checker.check(41000)
        assert crossed2 == 40000

        # Still no repeat
        assert checker.check(42000) is None

    def test_threshold_ordering(self):
        """Test 1.2.2: Thresholds are checked in order even if unsorted"""
        # Provide unsorted thresholds
        checker = ThresholdChecker(thresholds=[40000, 35000], budget=50000)

        # Should cross 35k first (sorted internally)
        crossed = checker.check(36000)
        assert crossed == 35000

    def test_multiple_thresholds_at_once(self):
        """Test 1.2.3: If multiple thresholds crossed at once, returns first"""
        checker = ThresholdChecker(thresholds=[35000, 40000, 45000], budget=50000)

        # Jump directly to 45k (crossing all three)
        # Should return first uncrossed threshold (35k)
        crossed = checker.check(46000)
        assert crossed == 35000

        # Next check should return 40k
        crossed2 = checker.check(46000)
        assert crossed2 == 40000

        # Next check should return 45k
        crossed3 = checker.check(46000)
        assert crossed3 == 45000

    def test_get_crossed_thresholds(self):
        """Test 1.2.4: Track all crossed thresholds"""
        checker = ThresholdChecker(thresholds=[35000, 40000, 45000], budget=50000)

        checker.check(36000)  # Cross 35k
        checker.check(41000)  # Cross 40k

        crossed_list = checker.get_crossed_thresholds()
        assert crossed_list == [35000, 40000]

    def test_reset(self):
        """Test 1.2.5: Reset crossed thresholds for new session"""
        checker = ThresholdChecker(thresholds=[35000], budget=50000)

        checker.check(36000)  # Cross threshold
        assert 35000 in checker.crossed

        checker.reset()
        assert len(checker.crossed) == 0

        # Should detect again after reset
        crossed = checker.check(36000)
        assert crossed == 35000


# ============================================================================
# Unit Tests - InterventionGenerator
# ============================================================================

class TestInterventionGenerator:
    """Test suite for InterventionGenerator component (TDD Section 1.3)"""

    def test_graduated_urgency(self):
        """Test 1.3.1: Messages have graduated urgency levels"""
        generator = InterventionGenerator()

        # 35k threshold (70%)
        msg1 = generator.generate(35000, 35000, 50000)
        assert "BUDGET CHECK" in msg1
        assert "planning" in msg1.lower()
        assert "15,000" in msg1  # Remaining tokens

        # 40k threshold (80%)
        msg2 = generator.generate(40000, 40000, 50000)
        assert "WARNING" in msg2
        assert "adjust" in msg2.lower()
        assert "10,000" in msg2

        # 43k threshold (86%)
        msg3 = generator.generate(43000, 43000, 50000)
        assert "CRITICAL" in msg3
        assert "urgent" in msg3.lower()
        assert "7,000" in msg3

        # 45k threshold (90%)
        msg4 = generator.generate(45000, 45000, 50000)
        assert "EMERGENCY" in msg4
        assert ("wrap up" in msg4.lower() or "ship" in msg4.lower())
        assert "5,000" in msg4

    def test_percentage_calculation(self):
        """Test 1.3.2: Percentage displayed correctly"""
        generator = InterventionGenerator()

        msg = generator.generate(35000, 35000, 50000)
        assert "70%" in msg

        msg = generator.generate(40000, 40000, 50000)
        assert "80%" in msg

    def test_remaining_tokens(self):
        """Test 1.3.3: Remaining tokens calculated correctly"""
        generator = InterventionGenerator()

        msg = generator.generate(35000, 35000, 50000)
        assert "15,000 tokens remaining" in msg or "15,000 tokens left" in msg


# ============================================================================
# Unit Tests - LearningTracker
# ============================================================================

class TestLearningTracker:
    """Test suite for LearningTracker component"""

    @pytest.fixture
    def temp_log_file(self, tmp_path):
        """Create temporary log file"""
        return tmp_path / "test_budget.jsonl"

    def test_record_threshold_crossing(self, temp_log_file):
        """Test: Threshold crossings logged correctly"""
        tracker = LearningTracker(log_file=temp_log_file, session_start=1000.0)

        tracker.record_threshold_crossing(
            threshold=35000,
            tokens=35200,
            timestamp=1500.0
        )

        # Check log file
        assert temp_log_file.exists()

        with open(temp_log_file) as f:
            event = json.loads(f.readline())

        assert event["type"] == "threshold_crossing"
        assert event["threshold"] == 35000
        assert event["tokens"] == 35200
        assert event["timestamp"] == 1500.0

    def test_task_completion_tracking(self, temp_log_file):
        """Test: Task completions tracked"""
        tracker = LearningTracker(log_file=temp_log_file, session_start=time.time())

        tracker.record_task_completion()
        tracker.record_task_completion()
        tracker.record_task_completion()

        assert tracker.tasks_completed == 3

    def test_metrics_calculation(self, temp_log_file):
        """Test: Metrics calculated correctly"""
        session_start = time.time() - 3600  # 1 hour ago
        tracker = LearningTracker(log_file=temp_log_file, session_start=session_start)

        # Simulate some activity
        tracker.record_threshold_crossing(35000, 35000, time.time())
        tracker.record_threshold_crossing(40000, 40000, time.time())
        tracker.record_task_completion()
        tracker.record_task_completion()
        tracker.record_task_completion()

        metrics = tracker.get_metrics(current_tokens=42000, budget=50000)

        assert metrics["session_tokens"] == 42000
        assert abs(metrics["budget_utilization"] - 0.84) < 0.01  # 42k/50k
        assert metrics["thresholds_crossed"] == 2
        assert metrics["tasks_completed"] == 3
        assert metrics["tokens_per_task"] == 14000  # 42k/3
        assert abs(metrics["session_duration_hours"] - 1.0) < 0.1  # ~1 hour


# ============================================================================
# Integration Tests
# ============================================================================

class TestModIntegration:
    """Test suite for full mod integration (TDD Section 2)"""

    @pytest.fixture
    def temp_mod_dir(self, tmp_path):
        """Create temporary mod directory with config"""
        mod_dir = tmp_path / "test_budget_mod"
        mod_dir.mkdir()

        # Create mod.json
        config = {
            "name": "test-budget-protector",
            "config": {
                "budget": 50000,
                "thresholds": [35000, 40000, 43000, 45000],
                "token_counting_method": "approximation",
                "track_learning": True,
                "log_file": "budget_protector.jsonl"
            }
        }

        with open(mod_dir / "mod.json", 'w') as f:
            json.dump(config, f)

        return mod_dir

    def test_end_to_end_flow(self, temp_mod_dir):
        """Test 2.1: Complete flow - tokens accumulate, thresholds crossed, warnings injected"""
        mod = Mod(temp_mod_dir)

        # Simulate messages totaling ~38k tokens
        messages = [
            {"content": "a" * 20000},  # ~5k tokens (total: 5k)
            {"content": "b" * 60000},  # ~15k tokens (total: 20k)
            {"content": "c" * 60000},  # ~15k tokens (total: 35k) → Warning 1!
            {"content": "d" * 20000},  # ~5k tokens (total: 40k) → Warning 2!
            {"content": "e" * 8000},   # ~2k tokens (total: 42k)
        ]

        results = []
        for msg in messages:
            result = mod.on_before_send(msg.copy())
            results.append(result)

        # Third message should have first warning (crossed 35k)
        assert "BUDGET CHECK" in results[2]["content"]
        assert "15,000" in results[2]["content"]  # Remaining

        # Fourth message should have second warning (crossed 40k)
        assert "WARNING" in results[3]["content"]
        assert "10,000" in results[3]["content"]  # Remaining

        # Fifth message should not (no new threshold)
        assert "BUDGET" not in results[4]["content"]

    def test_threshold_not_repeated(self, temp_mod_dir):
        """Test 2.2: Thresholds trigger only once"""
        mod = Mod(temp_mod_dir)

        # Cross 35k threshold
        msg1 = mod.on_before_send({"content": "a" * 140000})  # 35k tokens
        assert "BUDGET CHECK" in msg1["content"]

        # Stay above 35k, don't cross new threshold
        msg2 = mod.on_before_send({"content": "b" * 8000})  # +2k tokens (total 37k)
        assert "BUDGET" not in msg2["content"]

    def test_multiple_thresholds_in_sequence(self, temp_mod_dir):
        """Test 2.3: Multiple thresholds crossed sequentially"""
        mod = Mod(temp_mod_dir)

        # Cross all thresholds in one jump (edge case)
        # Should get first threshold warning
        msg = mod.on_before_send({"content": "x" * 200000})  # 50k tokens
        assert "BUDGET" in msg["content"]

        # Get metrics
        summary = mod.get_summary()
        assert summary["thresholds_crossed"] >= 1

    def test_hook_registration(self, temp_mod_dir):
        """Test 2.4: Mod registers hooks correctly"""
        mod = Mod(temp_mod_dir)
        hooks_dict = {}

        mod.register_hooks(hooks_dict)

        assert 'before_send' in hooks_dict
        assert mod.on_before_send in hooks_dict['before_send']

    def test_get_summary(self, temp_mod_dir):
        """Test 2.5: Summary provides accurate metrics"""
        mod = Mod(temp_mod_dir)

        # Send messages
        mod.on_before_send({"content": "a" * 140000})  # 35k
        mod.on_before_send({"content": "b" * 20000})  # +5k = 40k
        mod.mark_task_complete()
        mod.mark_task_complete()

        summary = mod.get_summary()

        assert summary["session_tokens"] == 40000
        assert summary["budget"] == 50000
        assert summary["remaining_tokens"] == 10000
        assert summary["budget_utilization"] == 0.8
        assert summary["thresholds_crossed"] == 2
        assert 35000 in summary["crossed_threshold_list"]
        assert 40000 in summary["crossed_threshold_list"]
        assert summary["tasks_completed"] == 2


# ============================================================================
# Performance Tests
# ============================================================================

class TestPerformance:
    """Test suite for performance characteristics (TDD Section 4)"""

    def test_token_counting_overhead(self):
        """Test: Token counting completes in <1ms"""
        counter = TokenCounter(method='approximation')

        text = "The quick brown fox jumps over the lazy dog. " * 100  # ~4500 chars

        import timeit

        time_taken = timeit.timeit(lambda: counter.count_tokens(text), number=100) / 100

        # Should be <1ms (0.001s)
        assert time_taken < 0.001, f"Token counting took {time_taken*1000:.2f}ms"

    def test_threshold_checking_overhead(self):
        """Test: Threshold checking is very fast"""
        checker = ThresholdChecker(thresholds=[35000, 40000, 43000, 45000], budget=50000)

        import timeit

        time_taken = timeit.timeit(lambda: checker.check(37000), number=1000) / 1000

        # Should be <0.1ms (0.0001s)
        assert time_taken < 0.0001, f"Threshold checking took {time_taken*1000:.2f}ms"

    def test_intervention_generation_overhead(self):
        """Test: Warning generation is fast"""
        generator = InterventionGenerator()

        import timeit

        time_taken = timeit.timeit(
            lambda: generator.generate(35000, 35000, 50000),
            number=100
        ) / 100

        # Should be <1ms
        assert time_taken < 0.001, f"Warning generation took {time_taken*1000:.2f}ms"

    def test_token_overhead_per_warning(self):
        """Test: Warnings add reasonable token overhead"""
        generator = InterventionGenerator()

        warnings = [
            generator.generate(35000, 35000, 50000),
            generator.generate(40000, 40000, 50000),
            generator.generate(43000, 43000, 50000),
            generator.generate(45000, 45000, 50000),
        ]

        for warning in warnings:
            # Rough token estimate: chars/4
            token_estimate = len(warning) // 4

            # Should be between 35-150 tokens (warnings are very concise)
            assert 35 <= token_estimate <= 150, f"Warning has {token_estimate} tokens"


# ============================================================================
# Edge Cases
# ============================================================================

class TestEdgeCases:
    """Test edge cases and error handling"""

    def test_empty_message(self):
        """Test: Handle empty messages gracefully"""
        counter = TokenCounter()

        tokens = counter.count_tokens("")
        assert tokens == 0

        total = counter.add_message("")
        assert total == 0

    def test_zero_budget(self):
        """Test: Handle zero budget without errors"""
        generator = InterventionGenerator()

        # Should not crash with zero budget
        msg = generator.generate(0, 0, 0)
        assert isinstance(msg, str)

    def test_negative_tokens(self):
        """Test: Handle invalid token counts"""
        checker = ThresholdChecker(thresholds=[35000], budget=50000)

        # Negative tokens shouldn't trigger
        result = checker.check(-1000)
        assert result is None

    def test_log_file_creation(self, tmp_path):
        """Test: Log file and directories created automatically"""
        log_path = tmp_path / "nested" / "dir" / "test.jsonl"

        tracker = LearningTracker(log_file=log_path, session_start=time.time())
        tracker.record_task_completion()

        # File and directories should be created
        assert log_path.exists()
        assert log_path.parent.exists()


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
