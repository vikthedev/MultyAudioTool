from enum import Enum
from pathlib import Path
from typing import Union, Dict, Optional, Literal

from lib.Constants import PATH, CLASS_NAME, REQUIRED, YES, NO
from lib.utils import Format, IO


class AudioProcessor(Enum):
    """Audio processing tool paths and utilities."""
    gst = {
        PATH: r'C:\Program Files\Dolby\Dolby Reference Player\gst-launch-1.0.exe',
        CLASS_NAME: 'GStreamer',
        REQUIRED: YES}
    sox = {
        PATH: r'.\bin\sox\sox.exe',
        CLASS_NAME: 'SoX',
        REQUIRED: YES}
    ffmpeg = {
        PATH: r'ffmpeg.exe',
        CLASS_NAME: 'FfMpeg',
        REQUIRED: YES}

    mediainfo = {  # cannot obtain 'dialnorm' for TrueHD
        PATH: r'.\bin\MediaInfo.exe',
        CLASS_NAME: 'MediaInfo'
    }
    eac3to = {  # cannot determine atmos in EAC3 or layouts
        PATH: r'.\bin\eac3to\eac3to.exe',
        CLASS_NAME: 'EAC3to'
    }
    truehdd = {   # for TrueHD only. can obtain 'duration' value but is very slow
        PATH: r'.\bin\truehdd.exe',
        CLASS_NAME: 'TrueHDD'
    }                                            #
    ffprobe = {  # cannot obtain 'dialnorm' value
        PATH: r'ffprobe.exe',
        CLASS_NAME: 'FfProbe'
    }
    dcadec = {  # as parser is good for DTS-HD MA only
        PATH: r'.\bin\dcadec\dcadec.exe',
        CLASS_NAME: 'DcaDec'
    }
    internal = {  # hack for custom internal processing
        PATH: r'',
        CLASS_NAME: 'Internal'
    }

    def __init__(self, value: Union[Dict[Enum, Optional[Union[str, Path]]], Enum]):
        """Initialize processor with resolved absolute path."""
        self.path: Path = value.get(PATH, '')
        self.class_name: str = Format.to_str(value.get(CLASS_NAME), strip=True) or self.name.capitalize()
        self._required: bool = value.get(REQUIRED, NO)

    @property
    def is_converter(self) -> bool:
        """Check if processor can convert audio."""
        return self in {AudioProcessor.gst,
                        AudioProcessor.sox,
                        AudioProcessor.ffmpeg,
                        AudioProcessor.eac3to,
                        AudioProcessor.dcadec,
                        AudioProcessor.internal}

    @property
    def is_parser(self) -> bool:
        """Check if processor can parse audio info."""
        return self in {AudioProcessor.mediainfo,
                        AudioProcessor.eac3to,
                        AudioProcessor.ffprobe,
                        AudioProcessor.truehdd,
                        AudioProcessor.dcadec,
                        AudioProcessor.internal}

    @property
    def available(self) -> bool:
        """Check if executable exists."""
        return self._available

    @available.setter
    def available(self, value: bool):
        """Set processor availability."""
        self._available = IO.is_executable_exists(self.path) \
            if value and not self._available and self.name != 'internal' else value

    @property
    def required(self) -> bool:
        """Check if executable required."""
        return self._required

    @property
    def path_raw(self) -> Path:
        """Return raw path as stored."""
        return self._path_raw

    @property
    def path(self) -> Path:
        """Return resolved absolute path."""
        return self._path

    @path.setter
    def path(self, path: Union[str, Path]):
        """Set and normalize path."""
        self._path_raw = Path(path or '')
        self._path = IO.absolute_path(path, allow_system_path=True)
        self._available = IO.is_executable_exists(self.path) if self.name != 'internal' else True

    @staticmethod
    def paths(absolute: bool = True, include: Literal["all", "converter", "parser"] = "all", ) -> Dict[str, str]:
        """Return paths for all, only converters, or only parsers."""
        return {
            s.name: str(s.path if absolute else s.path_raw)
            for s in AudioProcessor
            if (
                    include == "all"
                    or (include == "converter" and s.is_converter)
                    or (include == "parser" and s.is_parser)
            )
        }

    @classmethod
    def converters(cls, absolute: bool = True) -> dict[str, str]:
        """Return converter tool paths."""
        return cls.paths(absolute, "converter")

    @classmethod
    def parsers(cls, absolute: bool = True) -> dict[str, str]:
        """Return parser tool paths."""
        return cls.paths(absolute, "parser")

    @classmethod
    def by_name(cls, name: Optional[str]) -> Optional["AudioProcessor"]:
        """Return Enum member by its exact name, or None if not found."""
        return cls.__members__.get(name) if name else None

    @classmethod
    def by_class_name(cls, value: Optional[str]) -> Optional["AudioProcessor"]:
        """Lookup Enum member by string, return default or None if not found."""
        value_lower = value.lower()
        return next(
            (member for member in cls if member.class_name.lower() == value_lower),
            None
        )
