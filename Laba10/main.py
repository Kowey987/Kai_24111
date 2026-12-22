from fastapi import FastAPI, UploadFile
from PIL import Image
import numpy as np
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input, decode_predictions

app = FastAPI()
model = MobileNetV2(weights="imagenet")

@app.post("/predict")
def predict(file: UploadFile):
    img = Image.open(file.file).convert("RGB").resize((224, 224))
    x = preprocess_input(np.expand_dims(np.array(img), 0))
    preds = model.predict(x)
    top3 = decode_predictions(preds, top=3)[0]
    return {"predictions": [{"label": l, "prob": float(p)} for _, l, p in top3]}