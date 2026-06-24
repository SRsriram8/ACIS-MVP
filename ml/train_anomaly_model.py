from pathlib import Path
import joblib
from sklearn.ensemble import IsolationForest

X = [[0,0,0,0,0.1],[1,0,0,0,0.5],[2,1,0,0,1.0],[12,6,3,5,2.5],[20,10,5,7,3.1]]
model = IsolationForest(contamination=0.2, random_state=7).fit(X)
Path("ml/models").mkdir(parents=True, exist_ok=True)
joblib.dump(model, "ml/models/session_anomaly.joblib")
print("wrote ml/models/session_anomaly.joblib")
