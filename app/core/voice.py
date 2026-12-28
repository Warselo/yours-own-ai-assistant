RATE = 16000


class Voice:
    def __init__(self):
        self.chunks = []
        self.stream = None
        self.model = None

    def start(self):
        import sounddevice as sd

        self.chunks = []
        self.stream = sd.InputStream(
            samplerate=RATE, channels=1, dtype="float32", callback=self.collect
        )
        self.stream.start()

    def collect(self, data, frames, time, status):
        self.chunks.append(data.copy())

    def stop(self):
        self.stream.stop()
        self.stream.close()

    def recognize(self):
        import numpy as np
        from faster_whisper import WhisperModel

        if not self.chunks:
            return ""
        if self.model is None:
            self.model = WhisperModel("small", device="cpu", compute_type="int8")
        audio = np.concatenate(self.chunks)[:, 0]
        segments, _ = self.model.transcribe(audio, language="ru", vad_filter=True)
        return " ".join(segment.text.strip() for segment in segments)