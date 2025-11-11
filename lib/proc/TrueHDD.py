import re
import subprocess
from typing import Dict, Any, Union

from lib.base.AudioFormat import AudioFormat
from lib.utils import Format, Proc
from lib.proc import BaseAudioProcessor


class TrueHDD(BaseAudioProcessor):

    def get_audio_info(self) -> Dict[str, Any]:
        """Parse audio info using truehd."""
        result: Union[int, Dict[str, Any]] = {}
        try:
            output = subprocess.run(
                [self.processor.path, "info", str(self.context.file_in), "--loglevel", "off"],
                capture_output=True,
                text=True,
                check=True
            ).stdout

            pattern = (
                r"(?:.+?Sampling rate\s+(?P<samplerate>\d+\s*(?:k?hz|hz)))?"
                r"(?:.+?(?P<atmos>Dolby Atmos\s+true))?"
                r"(?:.+Number of channels\s+(?P<channels>\d))?"
                r"(?:.*?Channel assignment\s+(?P<layout>[A-Z, ]+))?"
                r"(?:.*?Dialogue Level\s+(?P<dialnorm>-?\d+)\s+dBFS)?"
                r"(?:.+?Duration\s+(?P<duration>\d+:\d+:\d+\.\d+))?"
                r"(?:.+?Average data rate\s+(?P<bitrate>[\d\.]+)\skbps\b)?"
            )
            # print(output)
            if match := re.search(pattern, output, flags=re.IGNORECASE | re.DOTALL):
                # print(match.groupdict())
                result['format'] = AudioFormat.TRUEHD_ATMOS if match.group("atmos") else AudioFormat.TRUEHD
                result['layout'] = match.group("layout")
                result['channels'] = match.group("channels")
                result['duration'] = Format.to_seconds(match.group("duration")) or None
                result['bitrate'] = match.group("bitrate") or None
                result['bitdepth'] = 32  # match.group("bitdepth") or None
                result['samplerate'] = match.group("samplerate") or None
                result['dialnorm'] = match.group("dialnorm")
        except (subprocess.CalledProcessError, ValueError, KeyboardInterrupt):
            Proc.handle_interrupt(None, process_name=self.processor.class_name)
            result = -1
        return result

    def extract_audio(self):
        """
https://github.com/truehdd/truehdd
truehdd.exe decode --loglevel error --progress --no-estimate-progress in_file.thd --presentation 2 --format w64 --output-path out_file
████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░ 4155123/13578666 frames (31%)
speed: 35.0x | timestamp: 00:57:42.600 | elapsed: 00:01:38 | ETA: 00:03:45
        :return:
        """
        ...

    def change_audio(self):
        ...

    def save_audio(self):
        ...
