import os
import re
from enum import Enum
from pathlib import Path
from typing import Dict, Optional, Union, List

from lib.Constants import EXT_SUFFIX, ALIAS, PARSER, CONVERTER, ENABLED, YES, NO
from lib.base import AudioProcessor
from lib.utils import Format


class AudioFormat(Enum):
    """Audio format type and supported parsers."""
    TRUEHD = {  # TRUEHD / TRUEHD_ATMOS share same sync word
        EXT_SUFFIX: "thd",
        ALIAS: ["TrueHD", "MLP FBA", "Dolby TrueHD"],  # typing aliases
        PARSER: [AudioProcessor.truehdd, AudioProcessor.eac3to],  # media info parsers
        CONVERTER: AudioProcessor.eac3to  # converters for this audio format
    }
    TRUEHD_ATMOS = {  # TRUEHD / TRUEHD_ATMOS share same sync word
        EXT_SUFFIX: "thd",
        ALIAS: ["TrueHD (Atmos)", "MLP FBA 16-ch", "Dolby TrueHD + Dolby Atmos"],
        PARSER: [AudioProcessor.truehdd, AudioProcessor.eac3to],
        CONVERTER: [AudioProcessor.gst, AudioProcessor.eac3to],
        ENABLED: YES
    }
    AC3 = {  # AC3 / EAC3 / EAC3_ATMOS share same sync word
        ALIAS: ["AC-3", "Dolby Digital"],
        PARSER: AudioProcessor.mediainfo,
        CONVERTER: AudioProcessor.eac3to
    }
    EAC3 = {
        ALIAS: ["E-AC-3", "E-AC3", "Dolby Digital Plus"],
        PARSER: [AudioProcessor.mediainfo],
        CONVERTER: AudioProcessor.eac3to
    }
    EAC3_ATMOS = {
        EXT_SUFFIX: "eac3",
        ALIAS: ["E-AC-3 JOC", "Dolby Digital Plus + Dolby Atmos"],
        PARSER: [AudioProcessor.mediainfo],
        CONVERTER: [AudioProcessor.gst, AudioProcessor.eac3to],
        ENABLED: YES
    }
    DTS_HD_MA = {
        EXT_SUFFIX: "dts",
        ALIAS: ["DTS-HD", "DTS Master Audio", "DTS-HD Master Audio", "DTS-HD MA", "DTS XLL"],
        PARSER: [AudioProcessor.mediainfo, AudioProcessor.dcadec]
    }
    DTS_HD_HRA = {
        EXT_SUFFIX: "dts",
        ALIAS: ["DTS High Resolution Audio", "DTS-HD High Resolution Audio", "DTS-HD HRA", "DTS XBR"]
    }
    DTS_CORE = {
        EXT_SUFFIX: "dts",
        ALIAS: ["DTS Core", "DTS Core Audio", "DTS"],
        PARSER: [AudioProcessor.mediainfo, AudioProcessor.ffprobe],
    }
    AAC = {
        PARSER: [AudioProcessor.ffprobe, AudioProcessor.mediainfo],
    }
    WAV = {
        ALIAS: ["WAV", "PCM"],
        PARSER: AudioProcessor.mediainfo,
        CONVERTER: AudioProcessor.internal,
    }
    W64 = {
        ALIAS: ["Wave64"],
        PARSER: AudioProcessor.mediainfo,
        CONVERTER: AudioProcessor.internal,
    }
    RAW = {
        ALIAS: ["Raw PCM"],
        PARSER: AudioProcessor.internal,
        CONVERTER: AudioProcessor.internal,
    }

    def __init__(self, value: Dict[Enum, Optional[Union[str, Dict]]]):
        """Initialize audio format aliases, parsers and converters."""
        # file suffix
        self.suffix = f".{value.get(EXT_SUFFIX, self.name).lower()}"
        # Prepere aliases list
        if isinstance((aliases := value.get(ALIAS, [self.name])), str):
            aliases = [aliases]
        aliases.append(self.name)
        # Precompute the canonical (primary) alias
        self._alias: str = next(a for a in aliases if isinstance(a, str))
        # Store normalized alias list once during init
        self._aliases: List[str] = list(dict.fromkeys(
            a.lower() for a in aliases if isinstance(a, str)
        ))

        # Store only valid parser and converters
        if isinstance((parsers := value.get(PARSER, None)), AudioProcessor):
            parsers = [parsers]
        self._parsers: List[AudioProcessor] = [p for p in parsers or [] if p.is_parser]

        if isinstance((converters := value.get(CONVERTER, None)), AudioProcessor):
            converters = [converters]
        self._converters: List[AudioProcessor] = [c for c in converters or [] if c.is_converter]

        self._enabled = value.get(ENABLED, NO) == YES and (self.parser is not None or self.converter is not None)

    @property
    def enabled(self) -> bool:
        """Check if executable exists."""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool):
        """Set processor availability."""
        self._enabled = (self.parser is not None or self.converter is not None) \
            if value and not self._enabled else value

    @property
    def parser(self) -> Optional[AudioProcessor]:
        """Return first valid parser for this format."""
        return next((p for p in self._parsers or [] if p.available), None)

    @property
    def converter(self) -> Optional[AudioProcessor]:
        """Return first valid converter for this format."""
        return next((p for p in self._converters or [] if p.available), None)

    @property
    def alias(self) -> Optional[str]:
        """Return the canonical alias (the first name in the list)."""
        return self._alias

    def is_valid_alias(self, value: Optional[str]) -> bool:
        """Check if the given name matches any alias (case-insensitive)."""
        return value.lower() in self._aliases if value else False

    @classmethod
    def by_name(cls, name: Optional[str]) -> Optional["AudioFormat"]:
        """Return Enum member by its exact name, or None if not found."""
        return cls.__members__.get(name) if name else None

    @classmethod
    def by_alias(cls, value: Optional[str], default: Optional["AudioFormat"] = None) -> Optional["AudioFormat"]:
        """Lookup Enum member by string, return default or None if not found."""
        if not value:
            return default
        value_lower = value.lower()
        return next(
            (member for member in cls if member.is_valid_alias(value_lower)),
            default
        )

    @staticmethod
    def by_magic_bytes(file: Path) -> Optional["AudioFormat"]:
        """Detect audio format by magic bytes."""
        result: Optional[AudioFormat] = None

        try:
            # read the first 250 bytes for quick format detection
            header = file.open("rb").read(250)
            if header.startswith(b"\x0B\x77"):
                result = AudioFormat.AC3
            elif b"\xF8\x72\x6F\xBA" in header:
                result = AudioFormat.TRUEHD
            elif (header.startswith(b"\x7F\xFE\x80\x01") or
                  header.startswith(b"\xFE\x7F\x01\x80")):  # minimal sign of DTS Core
                with file.open("rb") as f:
                    buffer = f.read(4 * 1024 * 1024 + 250)  # include header in the search
                    if b"\x64\x58\x20\x25" in buffer:  # MA extension sync
                        result = AudioFormat.DTS_HD_MA
                    elif b"\xD5\x55\x55\x5D" in buffer:  # HRA extension sync
                        result = AudioFormat.DTS_HD_HRA
                    else:
                        result = AudioFormat.DTS_CORE
            elif header.startswith((b"\xFF\xF1", b"\xFF\xF9")):
                result = AudioFormat.AAC
            elif len(header) >= 12 and header[0:4] == b"RIFF" and header[8:12] == b"WAVE":
                result = AudioFormat.WAV
            elif header.startswith(b"\x01\xB7\x44\x0E\xB6\x7D\x11\xD1\xA1\xC0\x00\xC0\x4F\xC3\x5D\xE0"):
                result = AudioFormat.W64
            else:
                # first try to find txt .INFO file for previously created RAW PCM
                ini = file.with_suffix(".info")
                if ((ini.is_file() and (header := ini.open("rb").read(250).decode("utf-8", errors="ignore"))
                     and bool(re.search(r"^(?P<has_section>\[[^\]]+\])|^(?P<has_kv_pair>[a-z0-9_]+\s*=)",
                                        Format.to_str(header, strip=True), flags=re.IGNORECASE)))
                        or os.path.getsize(file) > 1073741824):  # 1 GB minimum size
                    result = AudioFormat.RAW  # possible RAW PCM
        except (FileNotFoundError, OSError) as e:
            pass

        return result
