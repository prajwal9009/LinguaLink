from google.cloud import speech, translate_v2 as translate
import os
from pydub import AudioSegment
from google.cloud import translate_v3
import wave
import pyaudio
import audioop
import time

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\DELL\Downloads\cryptic-lattice-470716-k4-3409d7e0a4bc.json"
PROJECT_ID = "cryptic-lattice-470716-k4"

def record_until_silence(filename="output.wav", silence_threshold=1000, silence_duration=2, sample_rate=16000, chunk_size=1024, channels=1):
    """
    Records audio until silence is detected and saves it to a .wav file.

    :param filename: Output file name
    :param silence_threshold: Energy level below which is considered silence
    :param silence_duration: Seconds of silence before stopping
    :param sample_rate: Sampling rate (Hz)
    :param chunk_size: Frames per buffer
    :param channels: Number of channels (1=mono, 2=stereo)
    """
    audio_format = pyaudio.paInt16
    p = pyaudio.PyAudio()

    time.sleep(2)
    stream = p.open(format=audio_format,
                    channels=channels,
                    rate=sample_rate,
                    input=True,
                    frames_per_buffer=chunk_size)

    print("Recording... Speak into the microphone.")

    frames = []
    silence_start = None

    while True:
        
        data = stream.read(chunk_size)
        frames.append(data)

        # Measure volume (RMS)
        rms = audioop.rms(data, 2)

        if rms < silence_threshold:
            if silence_start is None:
                silence_start = time.time()
            elif time.time() - silence_start > silence_duration:
                print("Silence detected, stopping recording.")
                break
        else:
            silence_start = None  # reset if speech continues

    # Stop recording
    stream.stop_stream()
    stream.close()
    p.terminate()

    # Save to WAV
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(p.get_sample_size(audio_format))
        wf.setframerate(sample_rate)
        wf.writeframes(b"".join(frames))

    return filename

# def convert_to_wav(input_file, output_dir=None):
#     if not os.path.isfile(input_file):
#         raise FileNotFoundError(f"File not found: {input_file}")

#     # Extract filename without extension
#     base_name = os.path.splitext(os.path.basename(input_file))[0]

#     # Set output directory
#     if output_dir is None:
#         output_dir = os.path.dirname(input_file) or "."

#     # Ensure output directory exists
#     os.makedirs(output_dir, exist_ok=True)

#     # Create output path
#     wav_path = os.path.join(output_dir, base_name + ".wav")

#     # Load with librosa (it handles mp3, wav, etc.)
#     audio, sr = librosa.load(input_file, mono=True)  # force resample & mono

#     # Save as wav using soundfile
#     sf.write(wav_path, audio, sr, format="WAV")

#     return wav_path

def transcribe_file(audio_file: str) -> speech.RecognizeResponse:
    client = speech.SpeechClient()

    with open(audio_file, "rb") as f:
        audio_content = f.read()

    audio = speech.RecognitionAudio(content=audio_content)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        language_code="es",
    )

    response = client.recognize(config=config, audio=audio)

    # Each result is for a consecutive portion of the audio. Iterate through
    # them to get the transcripts for the entire audio file.
    for result in response.results:
        # The first alternative is the most likely one for this portion.
        print(f"Transcript: {result.alternatives[0].transcript}")

    text= result.alternatives[0].transcript

    return text

def translate_text(
    text: str = "YOUR_TEXT_TO_TRANSLATE",
    source_language_code: str = "es",
    target_language_code: str = "en",
) -> translate_v3.TranslationServiceClient:
    """Translate Text from a Source language to a Target language.
    Args:
        text: The content to translate.
        source_language_code: The code of the source language.
        target_language_code: The code of the target language.
            For example: "fr" for French, "es" for Spanish, etc.
            Find available languages and codes here:
            https://cloud.google.com/translate/docs/languages#neural_machine_translation_model
    """

    # Initialize Translation client.
    client = translate_v3.TranslationServiceClient()
    parent = f"projects/{PROJECT_ID}/locations/global"

    # MIME type of the content to translate.
    # Supported MIME types:
    # https://cloud.google.com/translate/docs/supported-formats
    mime_type = "text/plain"

    # Translate text from the source to the target language.
    response = client.translate_text(
        contents=[text],
        parent=parent,
        mime_type=mime_type,
        source_language_code=source_language_code,
        target_language_code=target_language_code,
    )

    # Display the translation for the text.
    # For example, for "Hello! How are you doing today?":
    # Translated text: Bonjour comment vas-tu aujourd'hui?
    for translation in response.translations:
        print(f"Translated text: {translation.translated_text}")

    return type(translation.translated_text)

print(translate_text("en este mundo solo hay dos caminos mandar obedecer el que tiene miedo ya perdió antes de empezar y cuando el poder habla todos escuchan"))