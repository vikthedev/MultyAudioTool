import cmath
import math
import os
import struct
import time
from pathlib import Path
from typing import Dict, Any, Optional, List, Union

from lib.base import AudioChannelLayout
from lib.base.AudioFormat import AudioFormat
from lib.proc import BaseAudioProcessor
from lib.utils import IO


class Internal(BaseAudioProcessor):
    def get_audio_info(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        try:
            """Parse INI file."""
            ini = self.context.file_in.with_suffix(".info")
            if ini.is_file() and (data := IO.read_ini(ini, "MEDIAINFO")) is not None:
                result['format_orig'] = data.get("format")
                result['duration'] = data.get("duration")
                result['bitrate'] = data.get("bitrate")
                result['bitdepth'] = data.get("bitdepth")
                result['layout'] = data.get("layout")
                result['channels'] = data.get("channels")
                result['samplerate'] = data.get("samplerate")
                result['dialnorm'] = data.get("dialnorm")
                result['parser'] = data.get("parser")
            else:  # or trying to guess bitdepth
                result['bitdepth'] = RawPCMAnalyzer(self.context.file_in).analyze()
            result['format'] = AudioFormat.RAW

        except KeyboardInterrupt:
            pass

        return result

    def extract_audio(self):
        log = self.context.log

        log.update({
            "updated_at": time.time(),
            "processed_num": self.context.audio_info.duration or 0,
            "total_num": self.context.audio_info.duration or 0,
            "percents_done": 100
        })

        self.progress_bar_log_out(f"Extraction...")

        self.context.file_out = self.context.file_in

        return 0

    def change_audio(self): ...

    def save_audio(self): ...


class RawPCMAnalyzer:
    """Analyzer for RAW PCM audio files (f32le, s24le, s16le) without external dependencies."""

    MIN_FILE_SIZE = 1 * 1024 ** 3  # 1 GB minimum size

    def __init__(self, filepath: Union[str, Path], block_size: int = 1024 * 1024):
        self.filepath = Path(filepath)
        self.block_size = block_size
        self.file_size = os.path.getsize(filepath)

    @staticmethod
    def calc_std(data: List[float]) -> float:
        """Calculate standard deviation of a list of numbers."""
        mean = sum(data) / len(data)
        return math.sqrt(sum((x - mean) ** 2 for x in data) / len(data)) if data else 0.0

    @staticmethod
    def unpack_s24le(block: bytes, max_samples: int = 4000) -> list[int]:
        """Unpack 24-bit little-endian samples from a block."""
        return [
            (b1 | (b2 << 8) | (b3 << 16)) - (1 << 24 if (b1 | (b2 << 8) | (b3 << 16)) & 0x800000 else 0)
            for i in range(0, min(len(block), max_samples * 3) - 2, 3)
            for b1, b2, b3 in [block[i:i + 3]]
        ]

    @staticmethod
    def sufficient_nonzero(samples: List[Union[int, float]], threshold: float = 0.05) -> bool:
        """Check if a sample block has at least threshold fraction of non-zero samples."""
        return sum(1 for x in samples if x != 0) / len(samples) >= threshold if samples else False

    @staticmethod
    def simple_fft(samples: List[float]) -> List[float]:
        """Compute basic DFT magnitudes of a sample block."""
        N = len(samples)
        return [
            abs(sum(cmath.exp(-2j * math.pi * k * n / N) * samples[n] for n in range(N)))
            for k in range(N // 2 + 1)
        ]

    @classmethod
    def has_audio_spectrum(cls, samples: List[float]) -> bool:
        """Determine if the block resembles audio by spectral peaks."""
        block_size = min(len(samples), 1024)
        amplitudes = cls.simple_fft(samples[:block_size])
        total_energy = sum(amplitudes)
        return total_energy > 0 and (sum(sorted(amplitudes)[-5:]) / total_energy) > 0.2

    def analyze_block(self, block: bytes) -> Optional[int]:
        """Analyze a single block to detect PCM type."""
        # f32le
        if len(block) >= 4:
            n = len(block) // 4
            samples32 = [x for x in struct.unpack("<" + "f" * min(n, 4000), block[:min(n, 4000) * 4]) if
                         math.isfinite(x)]
            if samples32 and self.sufficient_nonzero(samples32, 0.05):
                std32, maxabs = self.calc_std(samples32), max(abs(x) for x in samples32)
                if 1e-7 < std32 < 10 and 0.001 < maxabs <= 1.1:
                    return 32  # f32le PCM

        # s24le
        if len(block) >= 3 * 4000:
            samples24 = self.unpack_s24le(block, 4000)
            if self.sufficient_nonzero(samples24, 0.05) and self.has_audio_spectrum(samples24):
                if 5000 < self.calc_std(samples24) < 1e7:
                    return 24  # s24le PCM

        # s16le
        if len(block) >= 2 * 4000:
            n = len(block) // 2
            samples16 = struct.unpack("<" + "h" * min(n, 4000), block[:min(n, 4000) * 2])
            # noinspection PyTypeChecker
            if self.sufficient_nonzero(samples16, 0.05) and self.has_audio_spectrum(samples16):
                # noinspection PyTypeChecker
                if 50 < self.calc_std(samples16) < 40000:
                    return 16  # s16le PCM

        return None

    def analyze(self) -> Optional[int]:
        """Analyze the file and attempt to detect PCM format."""
        # Check minimum file size
        if self.file_size < self.MIN_FILE_SIZE:
            # File is too small to analyze
            return None

        # Positions to check: start, middle, end
        positions = [0]
        if self.file_size > 2 * self.block_size:
            positions.append(self.file_size // 2)
        if self.file_size > 3 * self.block_size:
            positions.append(max(self.file_size - self.block_size, 0))

        with open(self.filepath, "rb") as f:
            for pos in positions:
                f.seek(pos)
                if not (block := f.read(self.block_size)) or all(b == 0 for b in block):
                    continue
                block = block[:len(block) - (len(block) % 4)]
                if result := self.analyze_block(block):
                    return result
        # Could not detect PCM
        return None
