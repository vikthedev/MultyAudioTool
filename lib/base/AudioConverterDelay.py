from enum import Enum
from typing import Optional

from lib.base import AudioProcessor, AudioFormat


class AudioConverterDelay(Enum):
    gst_TRUEHD_RAW = -32
    gst_EAC3_RAW = 224
    dee_AC3 = -256

    @classmethod
    def get(cls, converter: AudioProcessor, conv_from: AudioFormat, conv_to: Optional[AudioFormat] = None) -> int:
        """Return delay falue in samples produced by audio converter
        during processing from-to formats."""
        if conv_from in [AudioFormat.EAC3_ATMOS, AudioFormat.AC3]:
            conv_from = AudioFormat.EAC3
        elif conv_from == AudioFormat.TRUEHD_ATMOS:
            conv_from = AudioFormat.TRUEHD
        if not conv_to or conv_to == AudioFormat.WAV:
            conv_to = AudioFormat.RAW
        name: AudioConverterDelay = cls.__members__.get(
            f"{converter.name}_{conv_from.name}_{conv_to.name}"
        )
        return name.value if name else 0
