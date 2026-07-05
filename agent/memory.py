from collections import deque


class ConversationMemory:
    """
    Stores the last N conversation turns (user + assistant).
    Used to give the agent context for follow-up questions.

    Example:
        memory = ConversationMemory(max_turns=5)
        memory.add("What is TCS package?", "TCS offers 4.1 LPA.")
        memory.add("What about Amazon?", "Amazon offers 28.6 LPA.")
        print(memory.get_history_text())
    """

    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.turns     = deque(maxlen=max_turns)

    def add(self, user_msg: str, assistant_msg: str):
        """Add a new turn to memory."""
        self.turns.append({
            "user":      user_msg,
            "assistant": assistant_msg
        })

    def get_history(self) -> list[dict]:
        """Return full history as list of dicts."""
        return list(self.turns)

    def get_history_text(self) -> str:
        """
        Return history as formatted string for injection into prompts.

        Example output:
            User: What is TCS package?
            Assistant: TCS offers 4.1 LPA.

            User: What about Amazon?
            Assistant: Amazon offers 28.6 LPA.
        """
        if not self.turns:
            return ""

        lines = []
        for turn in self.turns:
            lines.append(f"User: {turn['user']}")
            lines.append(f"Assistant: {turn['assistant']}")
            lines.append("")

        return "\n".join(lines).strip()

    def get_last_user_message(self) -> str:
        """Return the most recent user message."""
        if self.turns:
            return self.turns[-1]["user"]
        return ""

    def clear(self):
        """Reset memory."""
        self.turns.clear()

    def is_empty(self) -> bool:
        return len(self.turns) == 0

    def __len__(self):
        return len(self.turns)