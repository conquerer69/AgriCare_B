from fastai.vision.all import load_learner
import os

# Get absolute path to the project root (assuming export.pkl is at root)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MODEL_PATH = os.path.join(PROJECT_ROOT, 'export.pkl')

# Lazy loading
learn = None

def get_model():
    global learn
    if learn is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found at {MODEL_PATH}")
        learn = load_learner(MODEL_PATH)
    return learn

def predict_image(image):
    model = get_model()
    pred, pred_idx, probs = model.predict(image)
    return {
        'prediction': str(pred),
        'confidence': float(probs[pred_idx])
    }
