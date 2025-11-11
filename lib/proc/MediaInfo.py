import json
import subprocess
from typing import Dict, Any

from lib.proc import BaseAudioProcessor
from lib.utils import Format


class MediaInfo(BaseAudioProcessor):

    def get_audio_info(self) -> Dict[str, Any]:
        """Parse audio info using MediaInfo."""
        result: Dict[str, Any] = {}
        try:
            output = subprocess.run(
                [self.processor.path, str(self.context.file_in), "--Output=JSON"],
                capture_output=True,
                text=True,
                check=True
            )
            data = json.loads(output.stdout)
            for track in data.get("media", {}).get("track", []):
                if track.get("@type") != "Audio":
                    continue
                result['format'] = f"{track.get('Format')} {track.get('Format_AdditionalFeatures', '')}"
                result['duration'] = track.get("Duration")
                result['bitrate'] = Format.to_int(track.get("BitRate"), default=0) / 1000 or None
                result['bitdepth'] = track.get("BitDepth")
                result['layout'] = track.get("ChannelLayout")
                result['channels'] = track.get("Channels")
                result['samplerate'] = track.get("SamplingRate")
                result['dialnorm'] = track.get("extra", {}).get("dialnorm")
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyboardInterrupt):
            pass
        return result

    def extract_audio(self): ...

    def change_audio(self): ...

    def save_audio(self): ...
