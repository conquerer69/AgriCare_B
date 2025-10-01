from django.http import JsonResponse 
from django.views.decorators.csrf import csrf_exempt
import joblib
import numpy as np
import json
import google.generativeai as genai
import os

# Base directory for relative paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load the model and label encoder
model = joblib.load(os.path.join(BASE_DIR, 'crop_prediction_model.pkl'))
label_encoder = joblib.load(os.path.join(BASE_DIR, 'label_encoder.pkl'))

# Get API key from Railway environment variable
API_KEY = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')

@csrf_exempt
def predict(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        N = data['N']
        P = data['P']
        K = data['K']
        temperature = data['temperature']
        humidity = data['humidity']
        ph = data['ph']
        rainfall = data['rainfall']

        input_data = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
        predicted_label = model.predict(input_data)[0]
        predicted_crop = label_encoder.inverse_transform([predicted_label])[0]

        return JsonResponse({'predicted_crop': predicted_crop})

@csrf_exempt
def get_crop_info(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            crop_name = data.get('crop_name')
            customer_prompt = f"""
            You are an agriculture expert. Explain the crop "{crop_name}" in simple English for farmers.
            Use exact headings and bullet points as instructed.
            """
            
            response = gemini_model.generate_content(customer_prompt)
            gemini_output = response.text
            
            return JsonResponse({'crop_info': gemini_output})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
