from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from PIL import Image, UnidentifiedImageError
import os
import json
import google.generativeai as genai
from .ml_model import predict_image

# ✅ Configure Gemini API
API_KEY = os.getenv('GEMINI_API_KEY')  
genai.configure(api_key=API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')


@api_view(['POST'])
def predict(request):
    try:
        image_file = request.FILES.get('image')
        if not image_file:
            return JsonResponse({'status': 'error', 'message': 'No image file uploaded.'})

        try:
            image = Image.open(image_file)
            image.load()
        except UnidentifiedImageError:
            return JsonResponse({'status': 'error', 'message': 'Invalid image file.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Error opening image: {str(e)}'})

        # Call ML model
        result = predict_image(image)
        return JsonResponse({'status': 'success', 'result': result})

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@csrf_exempt
def get_disease_info(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            disease_name = data.get('disease_name')

            if not disease_name:
                return JsonResponse({'status': 'error', 'message': 'No disease name provided.'})

            # Prompt for Gemini
            customer_prompt = f"""
            You are an agriculture expert. Explain the plant disease "{disease_name}" in very simple English for farmers.
            Include:
            - Symptoms farmers will see
            - Causes of the disease
            - How it spreads
            - Simple prevention steps
            - Treatments (organic + chemical if available)
            Keep the language simple and clear.
            """

            response = gemini_model.generate_content(customer_prompt)
            gemini_output = response.text

            return JsonResponse({
                'status': 'success',
                'disease_info': gemini_output
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)
