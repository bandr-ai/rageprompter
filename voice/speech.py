"""Guard common emphasis leaks in the speech copy. Keep unfamiliar identifiers."""
import re

EMPHASIS = frozenset("""
IN ON OUT UP OFF AND OR BUT THE A AN TO OF AT BY NO NOT YES OK ONCE TWICE
ALL ONLY ONE TWO THREE WHY WHAT HOW WHEN WHERE WHO IS WAS ARE WERE DO DID DONE
MY THIS THAT SAME WHOLE ENTIRE JUST STILL AGAIN REALLY PLEASE STOP SAVE
WE YOU YOUR IT ME RE CAN DON DOESN WON DIDN BOAT DUMB STUPID FUCK FUCKING
""".split())


def speech_text(text):
    def spoken(match):
        word = match.group()
        return word.lower() if word in EMPHASIS else word

    text = re.sub(r"(?<=[A-Z])(['’])([A-Z]+)\b", lambda m: m[0].lower(), text)
    return re.sub(r"\b[A-Z]{2,}\b", spoken, text)
