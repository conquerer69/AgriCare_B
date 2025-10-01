from fastai.vision.all import load_learner
import os

# Path to the model relative to this file
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'export.pkl')

# Lazy loading
learn = None

def get_model():
    global learn
    if learn is None:
        learn = load_learner(MODEL_PATH)
    return learn

def predict_image(image):
    model = get_model()
    pred, pred_idx, probs = model.predict(image)
    return {
        'prediction': str(pred),
        'confidence': float(probs[pred_idx])
    }
