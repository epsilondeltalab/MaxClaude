"""Budget Protector - ModV1

Just-In-Time Resource Awareness through graduated token budget warnings.

Teaches agents to be token-efficient through operant conditioning:
- Track tokens in real-time
- Warn at thresholds (35k, 40k, 43k, 45k)
- Graduated urgency messaging
- Measure learning (efficiency improves over sessions)
- Track subscription usage (weekly/monthly limits)

Architecture:
- TokenCounter: Track session tokens
- ThresholdChecker: Detect threshold crossings
- InterventionGenerator: Create graduated warnings
- LearningTracker: Measure efficiency metrics
- SubscriptionTracker: Track usage against subscription limits

Reference: SDD.md and TDD.md in parent directory
"""

import json
import time
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Set

# Add paths for imports
_tools_dir = Path(__file__).resolve().parent.parent.parent / ".claude-tools"
if _tools_dir.exists() and str(_tools_dir) not in sys.path:
    sys.path.insert(0, str(_tools_dir))

_core_dir = Path(__file__).resolve().parent.parent.parent / "core"
if _core_dir.exists() and str(_core_dir) not in sys.path:
    sys.path.insert(0, str(_core_dir))

try:
    from subscription_tracker import SubscriptionTracker
    SUBSCRIPTION_TRACKING_AVAILABLE = True
except ImportError:
    SUBSCRIPTION_TRACKING_AVAILABLE = False

try:
    from mod_helpers import extract_text_content, prepend_text_content
    MOD_HELPERS_AVAILABLE = True
except ImportError:
    MOD_HELPERS_AVAILABLE = False
    # Silently use fallback (don't print - breaks hooks)

    def extract_text_content(msg):
        return msg.get("content", "")

    def prepend_text_content(msg, text):
        msg['content'] = f"{text}\n\n{msg['content']}"
        return msg


class TokenCounter:
    """Tracks token usage with multiple counting methods

    Methods:
    - approximation: chars/4 (fast, ~95% accurate)
    - tiktoken: Exact counting (slower, requires library)
    """

    def __init__(self, method: str = 'approximation'):
        self.method = method
        self.session_tokens = 0
        self.encoder = None

        if method == 'tiktoken':
            try:
                import tiktoken
                self.encoder = tiktoken.get_encoding("cl100k_base")
            except ImportError:
                print("Warning: tiktoken not available, falling back to approximation")
                self.method = 'approximation'

    def count_tokens(self, text: str) -> int:
        """Count tokens in text

        Args:
            text: String to count

        Returns:
            Estimated token count
        """
        if self.method == 'tiktoken' and self.encoder:
            return len(self.encoder.encode(text))
        else:
            # Approximation: ~4 chars per token
            return len(text) // 4

    def add_message(self, text: str) -> int:
        """Add message to session total

        Args:
            text: Message content

        Returns:
            Updated session total
        """
        tokens = self.count_tokens(text)
        self.session_tokens += tokens
        return self.session_tokens

    def get_session_total(self) -> int:
        """Get current session token count"""
        return self.session_tokens


class ThresholdChecker:
    """Monitors token usage against configured thresholds

    Triggers warnings when thresholds are crossed (once per threshold).
    """

    def __init__(self, thresholds: List[int], budget: int):
        self.thresholds = sorted(thresholds)  # Ensure ascending order
        self.budget = budget
        self.crossed: Set[int] = set()  # Track crossed thresholds

    def check(self, current_tokens: int) -> Optional[int]:
        """Check if any new threshold crossed

        Args:
            current_tokens: Current session token count

        Returns:
            Threshold value if newly crossed, None otherwise
        """
        for threshold in self.thresholds:
            if current_tokens >= threshold and threshold not in self.crossed:
                self.crossed.add(threshold)
                return threshold
        return None

    def get_crossed_thresholds(self) -> List[int]:
        """Get list of all crossed thresholds"""
        return sorted(list(self.crossed))

    def reset(self):
        """Reset crossed thresholds (for new session)"""
        self.crossed.clear()


class InterventionGenerator:
    """Generates graduated urgency messages based on budget status

    Message tone escalates as budget depletes:
    - 70%: Budget check (awareness)
    - 80%: Warning (adjust strategy)
    - 86%: Critical (prioritize completion)
    - 90%: Emergency (ship now)
    """

    def __init__(self, subscription_tracker: Optional['SubscriptionTracker'] = None):
        self.subscription_tracker = subscription_tracker

    def generate(self, threshold: int, tokens_used: int, budget: int) -> str:
        """Generate intervention message

        Args:
            threshold: Threshold that was crossed
            tokens_used: Current token count
            budget: Total budget

        Returns:
            Formatted warning message
        """
        remaining = budget - tokens_used
        percent = (tokens_used / budget) * 100 if budget > 0 else 100

        # Get subscription stats if available
        subscription_info = ""
        if self.subscription_tracker:
            try:
                period_stats = self.subscription_tracker.get_period_usage()
                sub_percent = period_stats['percent_used']
                sub_period = period_stats['period'].capitalize()
                subscription_info = f"\n{sub_period} subscription: {sub_percent:.1f}% used"
            except:
                pass  # Graceful degradation

        # Determine urgency level based on percentage
        percent_threshold = (threshold / budget) * 100 if budget > 0 else 100

        if percent_threshold <= 70:  # 35k for 50k budget
            return f"""[BUDGET CHECK: {tokens_used:,}/{budget:,} tokens ({percent:.0f}%)]{subscription_info}

{remaining:,} tokens remaining. Start planning:
- Can you be more concise?
- Prioritize critical work
- Defer low-priority tasks""".strip()

        elif percent_threshold <= 80:  # 40k
            return f"""[BUDGET WARNING: {tokens_used:,}/{budget:,} tokens ({percent:.0f}%)]{subscription_info}

Only {remaining:,} tokens left. Adjust now:
- Focus on core functionality
- Defer optimizations
- Be concise""".strip()

        elif percent_threshold <= 86:  # 43k
            return f"""[BUDGET CRITICAL: {tokens_used:,}/{budget:,} tokens ({percent:.0f}%)]{subscription_info}

Just {remaining:,} tokens. URGENT:
- Complete minimum viable work
- Skip documentation
- Prepare to ship""".strip()

        else:  # 45k+ (90%)
            return f"""[BUDGET EMERGENCY: {tokens_used:,}/{budget:,} tokens ({percent:.0f}%)]{subscription_info}

{remaining:,} tokens left. WRAP UP NOW:
- Ship current state immediately
- No new work
- Minimal summary only""".strip()


class LearningTracker:
    """Tracks resource efficiency metrics over time

    Metrics:
    - Token usage per session
    - Threshold crossings
    - Efficiency (tasks per token)
    - Budget utilization
    """

    def __init__(self, log_file: Path, session_start: float):
        self.log_file = log_file
        self.session_start = session_start
        self.threshold_events = []
        self.tasks_completed = 0

    def record_threshold_crossing(self, threshold: int, tokens: int, timestamp: float):
        """Record threshold crossing event

        Args:
            threshold: Threshold value crossed
            tokens: Current token count
            timestamp: Event timestamp
        """
        event = {
            "type": "threshold_crossing",
            "threshold": threshold,
            "tokens": tokens,
            "timestamp": timestamp,
            "session_time": timestamp - self.session_start
        }

        self.threshold_events.append(event)
        self._log_event(event)

    def record_task_completion(self):
        """Record task completion (for efficiency calculation)"""
        self.tasks_completed += 1

        event = {
            "type": "task_completion",
            "timestamp": time.time(),
            "tasks_total": self.tasks_completed
        }

        self._log_event(event)

    def _log_event(self, event: Dict[str, Any]):
        """Write event to JSONL log"""
        try:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(event) + '\n')
        except IOError as e:
            print(f"Warning: Cannot write to log file: {e}")

    def get_metrics(self, current_tokens: int, budget: int) -> Dict[str, Any]:
        """Calculate efficiency metrics

        Returns:
            Dict with efficiency metrics
        """
        session_duration_hours = (time.time() - self.session_start) / 3600

        return {
            "session_tokens": current_tokens,
            "budget_utilization": current_tokens / budget if budget > 0 else 0,
            "thresholds_crossed": len(self.threshold_events),
            "threshold_list": [e["threshold"] for e in self.threshold_events],
            "tasks_completed": self.tasks_completed,
            "tokens_per_task": current_tokens / self.tasks_completed if self.tasks_completed > 0 else 0,
            "efficiency": self.tasks_completed / current_tokens if current_tokens > 0 else 0,
            "session_duration_hours": session_duration_hours
        }


class Mod:
    """Budget Protector - Main Mod Class

    Integrates all components to provide resource awareness through
    graduated budget warnings.

    Components:
    - TokenCounter: Track session usage
    - ThresholdChecker: Monitor thresholds
    - InterventionGenerator: Create warnings
    - LearningTracker: Measure efficiency

    Hooks:
    - before_send: Inject warnings when thresholds crossed
    """

    def __init__(self, mod_path: Path):
        self.mod_path = mod_path
        self.config = self._load_config()
        self.log_file = mod_path / self.config["log_file"]

        # Session state
        self.session_start = time.time()

        # Initialize components
        self.token_counter = TokenCounter(
            method=self.config.get("token_counting_method", "approximation")
        )

        self.threshold_checker = ThresholdChecker(
            thresholds=self.config["thresholds"],
            budget=self.config["budget"]
        )

        # Initialize subscription tracker if enabled
        self.subscription_tracker = None
        if SUBSCRIPTION_TRACKING_AVAILABLE:
            sub_config = self.config.get("subscription_tracking", {})
            if sub_config.get("enabled", False):
                try:
                    storage_path = mod_path / sub_config.get("storage_file", "../../.claude-tools/.subscription_usage.jsonl")
                    storage_path = storage_path.resolve()  # Resolve relative path

                    self.subscription_tracker = SubscriptionTracker(
                        storage_path=storage_path,
                        subscription_limit=sub_config.get("subscription_limit", 350000),
                        period=sub_config.get("period", "week")
                    )
                except Exception as e:
                    print(f"[WARNING] Could not initialize subscription tracker: {e}")

        self.intervention_generator = InterventionGenerator(
            subscription_tracker=self.subscription_tracker
        )

        self.learning_tracker = LearningTracker(
            log_file=self.log_file,
            session_start=self.session_start
        ) if self.config.get("track_learning", True) else None

        # Log session start
        self._log_session_start()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from mod.json"""
        config_file = self.mod_path / "mod.json"
        with open(config_file, encoding='utf-8') as f:
            data = json.load(f)
            return data.get("config", {})

    def _log_session_start(self):
        """Log session initialization"""
        if self.learning_tracker:
            event = {
                "type": "session_start",
                "timestamp": time.time(),
                "budget": self.config["budget"],
                "thresholds": self.config["thresholds"],
                "method": self.config.get("token_counting_method", "approximation")
            }
            self.learning_tracker._log_event(event)

    def register_hooks(self, hooks_dict: Dict[str, list]):
        """Register hooks with mod system"""
        hooks_dict.setdefault('before_send', []).append(self.on_before_send)

    def on_before_send(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Hook: Before sending message

        Counts tokens, checks thresholds, injects warnings if needed.

        Args:
            message: Message dict (Claude API format)

        Returns:
            Modified message (warning prepended if threshold crossed)
        """
        try:
            # Extract text using helper
            text = extract_text_content(message)
            if not text:
                return message

            # Count tokens
            tokens = self.token_counter.count_tokens(text)
            current_tokens = self.token_counter.add_message(text)

            # Record to subscription tracker
            if self.subscription_tracker:
                try:
                    self.subscription_tracker.record_usage(tokens)
                except Exception as e:
                    print(f"[WARNING] Subscription tracking failed: {e}")

            # Check thresholds
            crossed_threshold = self.threshold_checker.check(current_tokens)

            if crossed_threshold:
                # Generate warning
                warning = self.intervention_generator.generate(
                    threshold=crossed_threshold,
                    tokens_used=current_tokens,
                    budget=self.config["budget"]
                )

                # Inject warning using helper
                message = prepend_text_content(message, warning)

                # Track learning
                if self.learning_tracker:
                    self.learning_tracker.record_threshold_crossing(
                        threshold=crossed_threshold,
                        tokens=current_tokens,
                        timestamp=time.time()
                    )

            return message

        except Exception as e:
            # Graceful degradation: Don't break message flow
            print(f"Error in budget-protector mod: {e}")
            import traceback
            traceback.print_exc()
            return message

    def mark_task_complete(self):
        """Mark a task as completed (for efficiency tracking)"""
        if self.learning_tracker:
            self.learning_tracker.record_task_completion()

    def get_summary(self) -> Dict[str, Any]:
        """Get session summary with metrics

        Returns:
            Dict with token usage, efficiency, thresholds crossed, subscription stats
        """
        current_tokens = self.token_counter.get_session_total()

        if self.learning_tracker:
            metrics = self.learning_tracker.get_metrics(
                current_tokens=current_tokens,
                budget=self.config["budget"]
            )
        else:
            metrics = {
                "session_tokens": current_tokens,
                "budget_utilization": current_tokens / self.config["budget"]
            }

        # Add threshold info
        metrics["thresholds_crossed"] = len(self.threshold_checker.get_crossed_thresholds())
        metrics["crossed_threshold_list"] = self.threshold_checker.get_crossed_thresholds()
        metrics["budget"] = self.config["budget"]
        metrics["remaining_tokens"] = self.config["budget"] - current_tokens

        # Add subscription stats if available
        if self.subscription_tracker:
            try:
                period_stats = self.subscription_tracker.get_period_usage()
                session_stats = self.subscription_tracker.get_session_usage()

                metrics["subscription"] = {
                    "period": period_stats["period"],
                    "tokens_used": period_stats["tokens_used"],
                    "limit": period_stats["subscription_limit"],
                    "percent_used": period_stats["percent_used"],
                    "status": period_stats["status"],
                    "projected_percent": period_stats["projected_percent"]
                }
            except Exception as e:
                print(f"[WARNING] Could not get subscription stats: {e}")

        return metrics
