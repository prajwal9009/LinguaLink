from django.shortcuts import render

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

from google.cloud import speech, translate_v2 as translate
import os
from pydub import AudioSegment
from google.cloud import translate_v3
import wave
import pyaudio
import audioop
import time

# from Main import translate_spanish_speech_to_english, convert_to_wav, translate_spanish_text_to_english, translate_audio_spanish_to_english
from Main_2 import record_until_silence, transcribe_file, translate_text

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\DELL\Downloads\cryptic-lattice-470716-k4-3409d7e0a4bc.json"
PROJECT_ID = "cryptic-lattice-470716-k4"

def home(request):
    return render(request, 'index.html')

@csrf_exempt
def process_audio(request):
    if request.method == "POST":
        try:
            path = record_until_silence()

            full_path = os.path.abspath(path)
            original_text = transcribe_file(path)
            # Initialize Translation client.
            client = translate_v3.TranslationServiceClient()
            parent = f"projects/{PROJECT_ID}/locations/global"

            mime_type = "text/plain"

            # Translate text from the source to the target language.
            response = client.translate_text(
                contents=[original_text],
                parent=parent,
                mime_type=mime_type,
                source_language_code='es',
                target_language_code='en',
            )

            # Display the translation for the text.
            # For example, for "Hello! How are you doing today?":
            # Translated text: Bonjour comment vas-tu aujourd'hui?
            for translation in response.translations:
                print(f"Translated text: {translation.translated_text}")

            return JsonResponse({
                "status": "success",
                "original_text": original_text,
                "translated_text": translation.translated_text,
                "audio_path": full_path
            })

        except Exception as e:
            return JsonResponse({"error": "There was a network issue"}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)

@csrf_exempt
def translate_text(request):
    if request.method == "POST":
        try:
            # Parse JSON payload from frontend
            data = json.loads(request.body.decode("utf-8"))
            text = data.get("text", "")

            if not text:
                return JsonResponse({"status": "error", "message": "No text provided"}, status=400)

            # Initialize Translation client.
            client = translate_v3.TranslationServiceClient()
            parent = f"projects/{PROJECT_ID}/locations/global"

            mime_type = "text/plain"

            # Translate text from the source to the target language.
            response = client.translate_text(
                contents=[text],
                parent=parent,
                mime_type=mime_type,
                source_language_code='es',
                target_language_code='en',
            )

            # Display the translation for the text.
            # For example, for "Hello! How are you doing today?":
            # Translated text: Bonjour comment vas-tu aujourd'hui?
            for translation in response.translations:
                print(f"Translated text: {translation.translated_text}")

            return JsonResponse({
                "status": "success",
                "original_text": text,
                "translated_text": translation.translated_text
            })

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "error", "message": "Invalid request method"}, status=405)

@csrf_exempt
def audio_process(request):
    if request.method == "POST":
        try:
            audio_file = request.FILES.get("audio_file")
            if not audio_file:
                return JsonResponse({"error": "No audio file received"}, status=400)

            save_dir = os.path.join("media", "audio")
            os.makedirs(save_dir, exist_ok=True)

            file_path = os.path.join(save_dir, audio_file.name)

            # Save uploaded file
            with open(file_path, "wb+") as destination:
                for chunk in audio_file.chunks():
                    destination.write(chunk)

            abs_path = os.path.abspath(file_path)
            print("Saved file path:", abs_path)

            # # ✅ Always convert to wav for SpeechRecognition
            # try:
            #     wav_path = convert_to_wav(abs_path)
            # except Exception as e:
            #     print("Conversion failed:", e)
            #     return JsonResponse({"error": f"Conversion failed: {e}"}, status=500)

            # ✅ Process wav file only
            original_text = transcribe_file(abs_path)
            # Initialize Translation client.
            client = translate_v3.TranslationServiceClient()
            parent = f"projects/{PROJECT_ID}/locations/global"

            mime_type = "text/plain"

            # Translate text from the source to the target language.
            response = client.translate_text(
                contents=[original_text],
                parent=parent,
                mime_type=mime_type,
                source_language_code='es',
                target_language_code='en',
            )

            # Display the translation for the text.
            # For example, for "Hello! How are you doing today?":
            # Translated text: Bonjour comment vas-tu aujourd'hui?
            for translation in response.translations:
                print(f"Translated text: {translation.translated_text}")

            return JsonResponse({
                "status": "success",
                "original_text": original_text,
                "translated_text": translation.translated_text
            })

        except Exception as e:
            print("Server error:", e)
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=405)
