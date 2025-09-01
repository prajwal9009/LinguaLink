import speech_recognition as sr
from googletrans import Translator
from langdetect import detect, detect_langs
from pydub import AudioSegment
import os
from pydub.utils import which
import tempfile
# from openai import AzureOpenAI

# Explicitly set ffmpeg + ffprobe for pydub
ffmpeg_path = r"C:\ffmpeg\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"
ffprobe_path = r"C:\ffmpeg\ffmpeg-8.0-essentials_build\bin\ffprobe.exe"

os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg_path)
os.environ["FFMPEG_BINARY"] = ffmpeg_path
os.environ["FFPROBE_BINARY"] = ffprobe_path

AudioSegment.converter = ffmpeg_path
AudioSegment.ffprobe = ffprobe_path

# def grammar_correction(text: str) -> str:
#     # Initialize Azure OpenAI client
#     client = AzureOpenAI(
#         api_key="2zkifKszbShO7odyqTWMuWmYQ6a1Hx2HPwm7RufqHd1sRiRzDaLSJQQJ99BHACYeBjFXJ3w3AAABACOGziBp",
#         api_version="2024-12-01-preview",
#         azure_endpoint="https://azureopenai-translator.openai.azure.com/"
#     )

#     # Call GPT model
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",   # Or your deployed Azure model name
#         messages=[
#             {
#                 "role": "system",
#                 "content": (
#                     "You are a helpful assistant. Correct grammar, punctuation, "
#                     "and sentence structure of the given text. Do not change meaning or context."
#                 )
#             },
#             {"role": "user", "content": text}
#         ],
#         temperature=0.0  # Keep it deterministic (no creative rewriting)
#     )

def convert_to_wav(input_file, output_dir=None):
    if not os.path.isfile(input_file):
        raise FileNotFoundError(f"File not found: {input_file}")

    # Extract filename without extension
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    # Set output directory
    if output_dir is None:
        output_dir = os.path.dirname(input_file) or "."

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Create output path
    wav_path = os.path.join(output_dir, base_name + ".wav")

    # Convert using pydub (ffmpeg under the hood)
    audio = AudioSegment.from_file(input_file)
    audio.export(wav_path, format="wav")

    return wav_path

def translate_spanish_speech_to_english():
    recognizer = sr.Recognizer()
    translator = Translator()

    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    # Convert speech to text (default Google recognizer)
    original_text = recognizer.recognize_google(audio)

    # Detect language
    language = detect(original_text)

    if language == "es":
        try:
            spanish_text = recognizer.recognize_google(audio, language="es-ES")
            print("You:", spanish_text)

            translation = translator.translate(spanish_text, src="es", dest="en")
            print("Translator:", translation.text)

            data = {}
            data['original'] = original_text
            data['translated'] = translation.text

            return data

        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
    else:
        data = {}
        data['original'] = original_text
        data['translated'] = original_text
        return data

def translate_spanish_text_to_english(spanish_text):
    translator = Translator()
    translation = translator.translate(spanish_text, src="es", dest="en")
    data = {}
    data['original'] = spanish_text
    data['translated'] = translation.text
    return(data)

def translate_audio_spanish_to_english(file_path, chunk_length_ms=30000):  # 30 sec chunks
    recognizer = sr.Recognizer()
    translator = Translator()
    audio_path = convert_to_wav(file_path)
    audio = AudioSegment.from_file(audio_path)

    results_original = []
    results_translated = []

    # Split audio into chunks
    for i, chunk in enumerate(audio[::chunk_length_ms]):
        # Use a safe temp file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            chunk.export(temp_file.name, format="wav")
            temp_path = temp_file.name

        try:
            with sr.AudioFile(temp_path) as source:
                audio_data = recognizer.record(source)

                try:
                    # Recognize speech
                    text = recognizer.recognize_google(audio_data, language="es-ES")
                    translated = translator.translate(text, src="es", dest="en").text
                    results_original.append(text)
                    results_translated.append(translated)
                except sr.UnknownValueError:
                    results_original.append("")
                    results_translated.append("[Unrecognized]")
                except sr.RequestError as e:
                    results_original.append("")
                    results_translated.append(f"[Google API error: {e}]")
        finally:
            # Ensure file is deleted after processing
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    # results_translated = grammar_correction(results_translated) 
    print(results_translated)

    return {
        "original": " ".join(results_original),
        "translated": " ".join(results_translated),
    }