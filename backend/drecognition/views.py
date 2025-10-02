from django.http import JsonResponse
from rest_framework.decorators import api_view
from django.views.decorators.csrf import csrf_exempt
from PIL import Image, UnidentifiedImageError
import os, json
import google.generativeai as genai
from .ml_model import predict_image

# ✅ Get API key from Render/Railway env variables
API_KEY = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=API_KEY)
gemini_model = genai.GenerativeModel('gemini-2.5-flash')


@api_view(['POST'])
def predict(request):
    try:
        image_file = request.FILES.get('image')
        if image_file is None:
            return JsonResponse({'status': 'error', 'message': 'No image file uploaded.'})

        print(f"DEBUG: Uploaded file: {image_file.name}, size={image_file.size}, type={image_file.content_type}")

        try:
            image = Image.open(image_file)
            image.load()
        except UnidentifiedImageError:
            return JsonResponse({'status': 'error', 'message': 'Invalid image file.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Error opening image: {str(e)}'})

        result = predict_image(image)
        return JsonResponse({'status': 'success', 'result': result})
    except Exception as e:
        print("ERROR in predict:", str(e))
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
def get_info_ds(request):   # ✅ match the URL name
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            disease_name = data.get('disease_name')

            if not disease_name:
                return JsonResponse({'status': 'error', 'message': 'No disease name provided.'})

            print("DEBUG: Disease name received ->", disease_name)

            # Prompt for Gemini
            customer_prompt = f"""
            You are an agriculture expert. Explain the plant disease "{disease_name}" 
            in very simple English for farmers.
            """

            response = gemini_model.generate_content(customer_prompt)

            # ✅ Defensive parsing (different SDK versions return differently)
            gemini_output = getattr(response, "text", None)
            if not gemini_output and hasattr(response, "candidates"):
                gemini_output = response.candidates[0].content.parts[0].text

            if not gemini_output:
                return JsonResponse({'status': 'error', 'message': 'Gemini API returned no text.'}, status=500)

            return JsonResponse({'status': 'success', 'disease_info': gemini_output})
        except Exception as e:
            print("ERROR in get_info_ds:", str(e))
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
