from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread

RATE = 16000
MODEL = "mlx-community/whisper-large-v3-turbo"
HINT = "Разговор с помощником на русском языке. Вопросы о кухне, делах и программировании."


class Voice:
    def __init__(self):
        self.chunks = []
        self.stream = None
        self.done = Event()
        # модель всегда работает в одном и том же потоке
        self.worker = ThreadPoolExecutor(max_workers=1)

    def start(self, on_text):
        import sounddevice as sd

        self.chunks = []
        self.done = Event()
        self.stream = sd.InputStream(
            samplerate=RATE, channels=1, dtype="float32", callback=self.collect
        )
        self.stream.start()
        Thread(target=self.live, args=(on_text, self.done), daemon=True).start()

    def collect(self, data, frames, time, status):
        self.chunks.append(data.copy())

    def live(self, on_text, done):
        """Пока идёт запись, распознаёт то, что уже сказано."""
        while not done.wait(0.5):
            try:
                text = self.recognize()
            except Exception:
                return  # ошибку покажет распознавание после «Стоп»
            if text and not done.is_set():
                on_text(text)

    def stop(self):
        self.done.set()
        self.stream.stop()
        self.stream.close()

    def recognize(self):
        return self.worker.submit(self.transcribe).result()

    def transcribe(self):
        import mlx_whisper
        import numpy as np

        chunks = list(self.chunks)
        if not chunks:
            return ""
        audio = np.concatenate(chunks)[:, 0]
        peak = float(np.abs(audio).max())
        if len(audio) < RATE // 2 or peak < 0.01:  # слишком мало или тишина
            return ""
        audio = audio / peak * 0.9  # тихую запись делаем громче
        result = mlx_whisper.transcribe(
            audio, path_or_hf_repo=MODEL, language="ru",
            initial_prompt=HINT, condition_on_previous_text=False,
        )
        return result["text"].strip()
