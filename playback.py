
import wave


class PlaybackError(Exception):
    pass


def play_audio(file_path: str) -> None:
    """Play a WAV file through the default speaker. Ctrl-C stops it early."""
    import numpy as np
    import sounddevice as sd

    try:
        with wave.open(file_path, "rb") as f:
            samplerate = f.getframerate()
            channels = f.getnchannels()
            frames = f.readframes(f.getnframes())
    except (OSError, wave.Error) as error:
        raise PlaybackError(f"Could not read the recording: {error}")

    audio = np.frombuffer(frames, dtype=np.int16).reshape(-1, channels)
    try:
        sd.play(audio, samplerate)
        sd.wait()
    except KeyboardInterrupt:
        sd.stop()
    except sd.PortAudioError as error:
        raise PlaybackError(f"Could not use the speaker: {error}")
