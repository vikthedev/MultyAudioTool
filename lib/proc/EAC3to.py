import re
import subprocess
import sys
from typing import Dict, Any

from lib.base.AudioFormat import AudioFormat
from lib.proc import BaseAudioProcessor
from lib.utils import Format


class EAC3to(BaseAudioProcessor):
    def get_audio_info(self) -> Dict[str, Any]:
        """Parse audio info using eac3to."""
        result: Dict[str, Any] = {}
        try:
            output = subprocess.run(
                [self.processor.path, str(self.context.file_in)],
                capture_output=True,
                text=True,
                check=True
            ).stdout
            print(output)
            line1, line2 = ([Format.to_str(line, strip=True) for line in output.splitlines()] + [None, None])[:2]

            # TODO: parse "core: DTS + AC3"
            pattern = (
                r"^(?P<format>[^,]+?),\s*"
                r"(?P<channels>[\d\./]+)\s*channels\b"
                r"(?:.*?(?P<duration>\d+:\d+:\d+))?"
                r"(?:.*?(?P<bitdepth>\d+)\s*bits\b)?"
                r"(?:.*?(?P<bitrate>\d+)kbps\b)?"
                r"(?:.*?(?P<samplerate>\d+\s*k?hz)\b)?"
                r"(?:.*?dialnorm:\s*(?P<dialnorm>-?\d+)dB\b)?"
            )

            if match := re.search(pattern, line1, flags=re.IGNORECASE):
                if (AudioFormat.by_alias(match.group("format")).name in
                        [AudioFormat.DTS_CORE.name, AudioFormat.DTS_HD_MA.name] and
                        line2 and "core" in line2.lower()):
                    result['format'] = AudioFormat.DTS_HD_MA
                else:
                    result['format'] = match.group("format")
                result['channels'] = match.group("channels")
                result['duration'] = Format.to_seconds(match.group("duration")) or None
                result['bitrate'] = match.group("bitrate") or None
                result['bitdepth'] = match.group("bitdepth") or None
                result['samplerate'] = match.group("samplerate") or None
                result['dialnorm'] = match.group("dialnorm")

        except (subprocess.CalledProcessError, ValueError, KeyboardInterrupt):
            pass
        return result

    def extract_audio(self): ...

    def change_audio(self): ...

    def save_audio(self): ...
