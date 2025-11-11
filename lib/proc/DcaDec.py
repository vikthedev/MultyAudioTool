import re
import subprocess
import sys
from typing import Dict, Any

from lib.base.AudioFormat import AudioFormat
from lib.proc import BaseAudioProcessor
from lib.utils import Format


class DcaDec(BaseAudioProcessor):

    def get_audio_info(self) -> Dict[str, Any]:
        """Parse audio info using dcadec (DTS Coherent Acoustics) decoder."""
        result: Dict[str, Any] = {}
        try:
            output = subprocess.run(
                [self.processor.path, str(self.context.file_in)],
                capture_output=True,
                text=True,
                check=True
            ).stdout

            line1, line2 = ([Format.to_str(line, strip=True) for line in output.splitlines()] + [None, None])[:2]

            pattern = (
                r"^(?P<format>[^:]+?):"
                r"(?:.*?(?P<channels>[\d\./]+)\s*ch,?)?"
                r"(?:.*?\((?P<layout>[A-Z ]+)\),?)?"
                r"(?:.*?(?P<samplerate>\d+\s*(?:k?hz)),?)?"
                r"(?:.*?(?P<bitdepth>\d+)\s*bit,?)?"
                r"(?:.*?(?P<bitrate>\d+)\s+kbps\b)?"
            )
            # print(output)
            if match := re.search(pattern, line1, flags=re.IGNORECASE):
                # print(match.groupdict())
                result['format'] = match.group("format")
                result['layout'] = match.group("layout")
                result['channels'] = match.group("channels")
                result['samplerate'] = match.group("samplerate") or None
                result['bitrate'] = match.group("bitrate") or None
                result['bitdepth'] = match.group("bitdepth") or None

        except (subprocess.CalledProcessError, ValueError, KeyboardInterrupt):
            pass
        return result

    def extract_audio(self): ...

    def change_audio(self): ...

    def save_audio(self): ...
