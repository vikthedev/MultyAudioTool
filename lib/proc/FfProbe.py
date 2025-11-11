import json
import subprocess
from typing import Dict, Any

from lib.utils import Format
from lib.proc import BaseAudioProcessor


class FfProbe(BaseAudioProcessor):
    def get_audio_info(self) -> Dict[str, Any]:
        """Parse audio info using ffprobe."""
        result: Dict[str, Any] = {}
        try:
            output = subprocess.run(
                [self.processor.path, "-hide_banner",
                 "-v", "quiet", "-print_format", "json",
                 "-show_streams", str(self.context.file_in)],
                capture_output=True,
                text=True,
                check=True
            )
            data = json.loads(output.stdout)
            for track in data.get("streams", {}):
                if track.get("codec_type") != "audio":
                    continue
                result['format'] = track.get("profile") \
                    if any(x in track.get("profile", "").lower() for x in ("atmos", "dts-hd")) \
                    else track.get("codec_name", '')
                result['duration'] = track.get("duration")
                result['bitrate'] = Format.to_int(track.get("bit_rate", default=0)) / 1000 or None
                result['bitdepth'] = track.get("bits_per_raw_sample")
                result['layout'] = track.get("channel_layout")
                result['channels'] = track.get("channels")
                result['samplerate'] = track.get("sample_rate")
                result['dialnorm'] = None  # ffprobe cannot obtain 'dialnorm' value
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyboardInterrupt):
            pass
        return result

    def extract_audio(self): ...

    def change_audio(self): ...

    def save_audio(self): ...
