"""
engine/voice.py — Vosk speech recognition + spaCy NLP + TTS
"""
import os
import json
import queue
import threading
import pyaudio
import pyttsx3
import spacy
from vosk import Model, KaldiRecognizer
from constants import LOCATIONS

# Shared queues (imported by game_screen.py)
CMD_QUEUE = queue.Queue()
LOG_QUEUE = queue.Queue()

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    print("❌ spaCy model not found. Run: python -m spacy download en_core_web_sm")
    nlp = None


class NLPEngine:
    _last_units  = []
    _last_action = None
    _last_target = None

    ACTION_MAP = {
        # move
        "move": "MOVE", "go": "MOVE", "run": "MOVE",
        "walk": "MOVE", "advance": "MOVE", "march": "MOVE",
        # attack
        "attack": "ATTACK", "fire": "ATTACK", "shoot": "ATTACK",
        "kill": "ATTACK", "engage": "ATTACK",
        # stop
        "stop": "STOP", "halt": "STOP", "freeze": "STOP",
        # jump
        "jump": "JUMP", "leap": "JUMP", "dodge": "JUMP",
        "evade": "JUMP", "hop": "JUMP",
        # shield
        "shield": "SHIELD", "defend": "SHIELD", "protect": "SHIELD",
        "block": "SHIELD", "cover": "SHIELD",
        # retreat
        "retreat": "RETREAT", "withdraw": "RETREAT",
        "escape": "RETREAT", "fall": "RETREAT",
        # heal
        "heal": "HEAL", "medic": "HEAL", "fix": "HEAL",
        "repair": "HEAL", "restore": "HEAL",
        # snipe
        "snipe": "SNIPE", "scope": "SNIPE",
        "precision": "SNIPE", "headshot": "SNIPE",
        # charge
        "charge": "CHARGE", "rush": "CHARGE", "dash": "CHARGE",
        "sprint": "CHARGE", "banzai": "CHARGE",
        # hold
        "hold": "HOLD", "stay": "HOLD", "guard": "HOLD",
        "stand": "HOLD", "maintain": "HOLD",
        # airstrike
        "airstrike": "AIRSTRIKE", "air": "AIRSTRIKE",
        "bomb": "AIRSTRIKE", "strike": "AIRSTRIKE", "nuke": "AIRSTRIKE",
        # regroup
        "regroup": "REGROUP", "rally": "REGROUP", "gather": "REGROUP",
        "reform": "REGROUP", "assemble": "REGROUP",
        # taunt
        "taunt": "TAUNT", "intimidate": "TAUNT", "roar": "TAUNT",
    }

    @classmethod
    def process(cls, text):
        if nlp is None:
            return {"units": [], "action": None, "target_loc": None, "raw": text}

        doc = nlp(text.lower())
        cmd = {"units": [], "action": None, "target_loc": None, "raw": text}

        for token in doc:
            w = token.lemma_

            # Unit detection
            if w in ("alpha", "team"):
                cmd["units"].extend(["soldier", "sniper"])
            elif w in ("bravo", "robot"):
                cmd["units"].append("robot")
            elif w in ("all", "everyone", "everybody", "unit"):
                cmd["units"] = ["soldier", "sniper", "robot"]
            elif w == "soldier":
                cmd["units"].append("soldier")
            elif w == "sniper":
                cmd["units"].append("sniper")

            # Action detection
            if w in cls.ACTION_MAP:
                cmd["action"] = cls.ACTION_MAP[w]

            # Location detection
            if w in LOCATIONS:
                cmd["target_loc"] = LOCATIONS[w]
            if not cmd["target_loc"]:
                if w == "up":
                    cmd["target_loc"] = "UP"
                elif w == "down":
                    cmd["target_loc"] = "DOWN"

        # "again / repeat" → reuse last
        if any(w in text for w in ("again", "repeat", "same")):
            cmd["action"]     = cls._last_action
            cmd["target_loc"] = cls._last_target

        # Fill units from memory
        if cmd["units"]:
            cls._last_units = list(cmd["units"])
        elif cls._last_units:
            cmd["units"] = list(cls._last_units)

        if cmd["action"]:
            cls._last_action = cmd["action"]
        if cmd["target_loc"]:
            cls._last_target = cmd["target_loc"]

        # Deduplicate
        cmd["units"] = list(dict.fromkeys(cmd["units"]))
        return cmd


def voice_listener_thread():
    """Background thread that listens to microphone and pushes commands."""
    model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "model")
    if not os.path.exists(model_path):
        print("⚠️  No Vosk model folder found — voice disabled.")
        return

    grammar = [
        "soldier", "sniper", "robot", "all", "team", "alpha", "bravo", "everyone",
        "attack", "fire", "shoot", "move", "go", "run", "stop", "jump", "leap", "dodge",
        "shield", "defend", "retreat", "heal", "medic", "snipe", "charge", "rush", "dash",
        "hold", "guard", "airstrike", "bomb", "regroup", "rally", "taunt", "again", "repeat",
        "ridge", "base", "flank", "center", "outpost", "north", "home", "left", "right",
        "up", "down", "front", "back", "forward", "rear", "[unk]"
    ]
    rec    = KaldiRecognizer(Model(model_path), 16000, json.dumps(grammar))
    pa     = pyaudio.PyAudio()
    stream = pa.open(format=pyaudio.paInt16, channels=1, rate=16000,
                     input=True, frames_per_buffer=4000)
    stream.start_stream()

    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            text = json.loads(rec.Result()).get("text", "")
            if text and text != "[unk]":
                print(f"🎙  {text}")
                cmd = NLPEngine.process(text)
                if cmd["action"] and cmd["units"]:
                    CMD_QUEUE.put(cmd)
                    LOG_QUEUE.put(f"🎙 {text}")


_tts_lock = threading.Lock()

def speak(text):
    """Say something via TTS in a background thread."""
    def _run():
        with _tts_lock:
            try:
                e = pyttsx3.init()
                e.setProperty("rate", 185)
                e.say(text)
                e.runAndWait()
            except Exception:
                pass
    threading.Thread(target=_run, daemon=True).start()


def start_voice_thread():
    """Launch the voice listener in a daemon thread."""
    threading.Thread(target=voice_listener_thread, daemon=True).start()
