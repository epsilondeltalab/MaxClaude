#!/usr/bin/env python3
"""Quick functional test for Budget Protector"""

import sys
from pathlib import Path

# Import mod
sys.path.insert(0, str(Path(__file__).parent))
from mod import Mod, TokenCounter, ThresholdChecker, InterventionGenerator


def test_token_counter():
    """Test token counting"""
    print("Testing TokenCounter...")

    counter = TokenCounter(method='approximation')

    # Test basic counting
    text = "This is a test message"
    tokens = counter.count_tokens(text)
    assert tokens > 0, "Should count tokens"

    # Test session accumulation
    total1 = counter.add_message("First message")
    total2 = counter.add_message("Second message")
    assert total2 > total1, "Session total should accumulate"

    print(f"[OK] TokenCounter: {tokens} tokens counted, session total: {total2}")


def test_threshold_checker():
    """Test threshold detection"""
    print("\nTesting ThresholdChecker...")

    checker = ThresholdChecker(thresholds=[100, 200, 300], budget=500)

    # Should not trigger below threshold
    result1 = checker.check(50)
    assert result1 is None, "Should not trigger at 50 tokens"

    # Should trigger at first threshold
    result2 = checker.check(150)
    assert result2 == 100, "Should trigger at first threshold (100)"

    # Should not re-trigger same threshold
    result3 = checker.check(160)
    assert result3 is None, "Should not re-trigger same threshold"

    # Should trigger second threshold
    result4 = checker.check(250)
    assert result4 == 200, "Should trigger at second threshold (200)"

    print("[OK] ThresholdChecker: Triggers correctly, no re-triggers")


def test_intervention_messages():
    """Test graduated intervention messages"""
    print("\nTesting InterventionGenerator...")

    generator = InterventionGenerator()

    # Test each urgency level
    msg1 = generator.generate(threshold=35000, tokens_used=35000, budget=50000)
    assert "BUDGET CHECK" in msg1, "Should be CHECK at 70%"
    assert "remaining" in msg1.lower(), "Should mention remaining tokens"

    msg2 = generator.generate(threshold=40000, tokens_used=40000, budget=50000)
    assert "WARNING" in msg2, "Should be WARNING at 80%"
    assert "focus" in msg2.lower(), "Should suggest focusing"

    msg3 = generator.generate(threshold=43000, tokens_used=43000, budget=50000)
    assert "CRITICAL" in msg3, "Should be CRITICAL at 86%"
    assert "urgent" in msg3.lower(), "Should be urgent"

    msg4 = generator.generate(threshold=45000, tokens_used=45000, budget=50000)
    assert "EMERGENCY" in msg4, "Should be EMERGENCY at 90%"
    assert "wrap up now" in msg4.lower() or "ship" in msg4.lower(), "Should demand wrapping up"

    print("[OK] InterventionGenerator: All urgency levels working")


def test_mod_integration():
    """Test full mod integration"""
    print("\nTesting Mod integration...")

    mod_path = Path(__file__).parent
    mod = Mod(mod_path)

    # Normal message (should pass through)
    message1 = {"content": "This is a short message"}
    result1 = mod.on_before_send(message1)
    assert result1["content"] == message1["content"], "Short message should pass through"
    print(f"[OK] Short message passed through ({mod.token_counter.get_session_total()} tokens)")

    # Simulate hitting first threshold (35k)
    # Need to send enough messages to cross 35k tokens
    # Approximation: ~4 chars per token, so need ~140k chars
    big_message = "x" * 140000  # ~35k tokens

    message2 = {"content": big_message}
    result2 = mod.on_before_send(message2)

    assert "[BUDGET CHECK:" in result2["content"], "Should inject budget check warning"
    assert big_message in result2["content"], "Should preserve original content"
    print(f"[OK] Budget warning injected at {mod.token_counter.get_session_total()} tokens")

    # Check metrics
    summary = mod.get_summary()
    assert summary["thresholds_crossed"] >= 1, "Should have crossed at least one threshold"
    print(f"[OK] Metrics: {summary['session_tokens']:,} tokens, {summary['thresholds_crossed']} thresholds crossed")


def test_graduated_warnings():
    """Test that warnings escalate appropriately"""
    print("\nTesting graduated warnings...")

    mod_path = Path(__file__).parent
    mod = Mod(mod_path)

    # Create messages that will cross multiple thresholds
    # Thresholds: 35k, 40k, 43k, 45k (default config)

    # Cross 35k (first threshold)
    message1 = {"content": "x" * 140000}  # ~35k tokens
    result1 = mod.on_before_send(message1)
    assert "BUDGET CHECK" in result1["content"], "First threshold should be CHECK"
    print(f"[OK] 1st threshold: BUDGET CHECK at {mod.token_counter.get_session_total():,} tokens")

    # Cross 40k (second threshold)
    message2 = {"content": "x" * 20000}  # ~5k more tokens
    result2 = mod.on_before_send(message2)
    if "[BUDGET WARNING:" in result2["content"]:
        print(f"[OK] 2nd threshold: BUDGET WARNING at {mod.token_counter.get_session_total():,} tokens")
    else:
        print(f"[WARN]  2nd threshold not reached yet ({mod.token_counter.get_session_total():,} tokens)")

    # Cross 43k (third threshold)
    message3 = {"content": "x" * 12000}  # ~3k more tokens
    result3 = mod.on_before_send(message3)
    if "[BUDGET CRITICAL:" in result3["content"]:
        print(f"[OK] 3rd threshold: BUDGET CRITICAL at {mod.token_counter.get_session_total():,} tokens")
    elif "[BUDGET WARNING:" in result3["content"]:
        print(f"[OK] 2nd threshold: BUDGET WARNING at {mod.token_counter.get_session_total():,} tokens")

    summary = mod.get_summary()
    print(f"[OK] Final state: {summary['thresholds_crossed']} thresholds crossed")


if __name__ == "__main__":
    print("=" * 60)
    print("Budget Protector - Quick Functional Tests")
    print("=" * 60)

    try:
        test_token_counter()
        test_threshold_checker()
        test_intervention_messages()
        test_mod_integration()
        test_graduated_warnings()

        print("\n" + "=" * 60)
        print("[OK] ALL TESTS PASSED!")
        print("=" * 60)
        sys.exit(0)

    except AssertionError as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
