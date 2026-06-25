from pathlib import Path
import joblib

MODEL_PATH = Path("ml/models/command_classifier.joblib")

def classify_text(text: str) -> tuple[str, float]:
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        probs = model.predict_proba([text])[0]
        idx = int(probs.argmax())
        return str(model.classes_[idx]), float(probs[idx])
    lowered = text.lower()
    if any(x in lowered for x in ["wget", "curl", "union select", "shell.php", "/etc/passwd", "bash -i"]):
        return "malicious", 0.72
    return "benign", 0.55
