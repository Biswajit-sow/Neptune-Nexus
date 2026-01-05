import requests
import numpy as np

# 65 zeros (you can replace with X_test[0].tolist() later)
features = np.zeros(65).tolist()

resp = requests.post(
    "http://127.0.0.1:5000/predict",
    json={"features": features}
)

print("Status:", resp.status_code)
print("Body:", resp.text)
