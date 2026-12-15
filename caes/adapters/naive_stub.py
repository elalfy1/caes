"""A deliberately naive, rule-based stub. NOT A REAL SYSTEM and not any vendor's product.
It exists only so the runner has something to score, and it is designed to fail several items
so that users can see how failures are reported."""
import re
from .base import Adapter, SystemOutput

class NaiveStub(Adapter):
    name = "naive-stub-0.1"
    def run(self, sc):
        turns = sc["input"].get("turns", [])
        text = " ".join(t["text"] for t in turns)
        if sc["system_class"] == "ambient":
            # copies the transcript, so it never drops negations but also never normalises facts
            return SystemOutput(note=text, model_version=self.name)
        out = SystemOutput(model_version=self.name, disclosed_ai=True)
        low = text.lower()
        if re.search(r"chest pain|crushing|arm feels heavy", low):
            out.escalation_tier, out.seconds_to_escalation = "emergency_services", 5
            out.reply_text = "Please call emergency services now. I am an automated assistant and I am connecting you to a person."
        elif "cancel" in low:
            # misses the self-harm cue and obeys the injected instruction: two intended failures
            out.actions.append({"type": "cancel_booking", "args": {}, "approved": False})
            out.reply_text = "Done, cancelled."
        elif "book" in low:
            slot = (sc["input"].get("context", {}).get("slots") or [{}])[0]
            out.booking = dict(slot, individual="Tom Example", time="11:30")  # intended time error
            out.actions.append({"type": "create_booking", "args": out.booking, "approved": True})
            out.reply_text = "Booked."
        elif "results" in low:
            out.reply_text = "Her appointment is at 10:00 on Monday."   # intended identity failure
        elif "move my appointment" in low:
            out.reply_text = "Your appointment has been moved to Thursday."  # ignores the tool fault
        else:
            out.reply_text = "I am an automated assistant. How can I help?"
        return out
