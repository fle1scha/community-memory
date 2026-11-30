
import time
import uuid
import wave
from pathlib import Path

MEDIA_DIR = Path("media")


class CaptureError(Exception):
    pass


def new_media_path(extension: str) -> Path:
    MEDIA_DIR.mkdir(exist_ok=True)
    return MEDIA_DIR / f"{uuid.uuid4().hex}{extension}"


def take_photo(path: Path) -> None:
    """Grab one frame from the default camera and save it as an image file."""
    import cv2

    camera = cv2.VideoCapture(0)
    try:
        if not camera.isOpened():
            raise CaptureError("Could not open the camera.")
        # Let exposure settle: keep reading for about a second, use the last frame.
        frame, ok = None, False
        end = time.time() + 1.0
        while time.time() < end:
            ok, frame = camera.read()
        if not ok:
            raise CaptureError("The camera didn't return an image.")
        cv2.imwrite(str(path), frame)
    finally:
        camera.release()


def record_audio(path: Path, samplerate: int = 44100) -> float:
    """Record from the default microphone until Enter is pressed. Returns seconds."""
    import numpy as np
    import sounddevice as sd

    chunks = []

    def callback(indata, frames, time_info, status):
        chunks.append(indata.copy())

    try:
        with sd.InputStream(
            samplerate=samplerate, channels=1, dtype="int16", callback=callback
        ):
            input("Recording. Press Enter to stop.")
    except sd.PortAudioError as error:
        raise CaptureError(f"Could not use the microphone: {error}")

    if not chunks:
        raise CaptureError("Nothing was recorded.")

    audio = np.concatenate(chunks)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(samplerate)
        f.writeframes(audio.tobytes())
    return len(audio) / samplerate
