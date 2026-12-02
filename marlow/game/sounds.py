"""Procedural sound effect generator and audio manager for Marlow AI 2D Minecraft Game."""

import math
import os
import struct
import wave
from pathlib import Path
from typing import Dict, Optional


class SoundManager:
    """Generates procedural WAV sound effects and plays them safely via platform audio."""

    def __init__(self, sounds_dir: Optional[Path] = None) -> None:
        self.sounds_dir = sounds_dir or (Path(__file__).parent / "assets" / "sounds")
        self.sounds_dir.mkdir(parents=True, exist_ok=True)
        self._sound_paths: Dict[str, Path] = {}
        self._init_sounds()

    def _init_sounds(self) -> None:
        """Ensure all required procedural sound effects exist."""
        self._create_tone("place", freq=320, duration=0.08, tone_type="square")
        self._create_tone("break", freq=180, duration=0.10, tone_type="noise")
        self._create_tone("click", freq=800, duration=0.04, tone_type="sine")
        self._create_tone("bell", freq=880, duration=0.40, tone_type="bell")
        self._create_tone("terminal", freq=600, duration=0.15, tone_type="saw")
        self._create_tone("celebrate", freq=523.25, duration=0.35, tone_type="fanfare")

    def _create_tone(
        self,
        name: str,
        freq: float = 440.0,
        duration: float = 0.1,
        volume: float = 0.4,
        tone_type: str = "sine",
    ) -> Path:
        filepath = self.sounds_dir / f"{name}.wav"
        self._sound_paths[name] = filepath
        if filepath.exists():
            return filepath

        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        with wave.open(str(filepath), "w") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)

            for i in range(n_samples):
                t = float(i) / sample_rate
                decay = max(0.0, 1.0 - (i / n_samples))

                if tone_type == "sine":
                    val = math.sin(2.0 * math.pi * freq * t)
                elif tone_type == "square":
                    val = 1.0 if math.sin(2.0 * math.pi * freq * t) > 0 else -1.0
                elif tone_type == "saw":
                    period = 1.0 / freq
                    val = 2.0 * ((t % period) / period) - 1.0
                elif tone_type == "bell":
                    val = (
                        math.sin(2.0 * math.pi * freq * t)
                        + 0.5 * math.sin(2.0 * math.pi * (freq * 2.76) * t)
                    ) * (decay ** 1.5)
                elif tone_type == "fanfare":
                    note_freq = freq * (1.25 if t > 0.15 else 1.0)
                    val = math.sin(2.0 * math.pi * note_freq * t)
                elif tone_type == "noise":
                    # Pseudo noise with harmonic sweep
                    val = math.sin(2.0 * math.pi * (freq - (freq * 0.5 * (i / n_samples))) * t)
                    if (i % 7) == 0:
                        val = -val
                else:
                    val = math.sin(2.0 * math.pi * freq * t)

                sample = int(volume * 32767.0 * decay * val)
                sample = max(-32767, min(32767, sample))
                wav_file.writeframes(struct.pack("<h", sample))

        return filepath

    def play(self, sound_name: str) -> None:
        """Play procedural sound through native platform audio if available, otherwise ignore gracefully."""
        filepath = self._sound_paths.get(sound_name)
        if not filepath or not filepath.exists():
            return

        if os.environ.get("PYTEST_CURRENT_TEST"):
            return

        try:
            import winsound
            winsound.PlaySound(str(filepath), winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            # Sound device may not be present in container, Linux, or test harness
            pass


sound_manager = SoundManager()
