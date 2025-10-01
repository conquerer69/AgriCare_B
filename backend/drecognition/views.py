from django.http import JsonResponse
from rest_framework.decorators import api_view
from .ml_model import predict_image
from PIL import Image, UnidentifiedImageError
import os
import json
from django.views.decorators.csrf import csrf_exempt
import google.generativeai as genai

# ✅ Get API key from Railway environment variable
API_KEY = os.getenv('GEMINI_API_KEY')  # <- set this in Railway variables

genai.configure(api_key=API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')


@api_view(['POST'])
def predict(request):
    try:
        # Get the uploaded image file from the request
        image_file = request.FILES.get('image')

        # Check if the image file is received
        if image_file is None:
            return JsonResponse({'status': 'error', 'message': 'No image file uploaded.'})

        # Debug: Print details about the uploaded file
        print(f"Uploaded file: {image_file.name}, Size: {image_file.size}, Type: {image_file.content_type}")

        # Open the image file as a PIL image
        try:
            image = Image.open(image_file)
            image.load()  # Load the image to ensure it's valid
        except UnidentifiedImageError:
            return JsonResponse({'status': 'error', 'message': 'The uploaded file is not a valid image.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Error opening image: {str(e)}'})

        # Pass the image to the prediction function
        result = predict_image(image)

        # Return the prediction result
        return JsonResponse({'status': 'success', 'result': result})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@csrf_exempt
def get_disease_info(request):
    if request.method == 'POST':
        try:
            # Parse the JSON body of the request
            data = json.loads(request.body)
            disease_name = data.get('disease_name')

            if not disease_name:
                return JsonResponse({'status': 'error', 'message': 'No disease name provided.'})

            # Prepare the prompt for the Gemini API
            customer_prompt = f"""
            You are an agriculture expert. Explain the plant disease "{disease_name}" in very simple English for farmers.  
            ...
            """

            # Use the Gemini model to generate content
            response = gemini_model.generate_content(customer_prompt)
            gemini_output = response.text

            # Return the generated disease information
            return JsonResponse({
                'status': 'success',
                'disease_info': gemini_output
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
