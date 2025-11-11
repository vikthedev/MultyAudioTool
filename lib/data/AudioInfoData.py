from dataclasses import dataclass, field
from typing import Optional, Dict, Union

from lib.base.AudioFormat import AudioFormat
from lib.base.AudioProcessor import AudioProcessor
from lib.base import AudioChannelLayout, AudioChannelName
from lib.data import UpdatableMixin
from lib.utils import Format, Audio


@dataclass
class AudioInfoData(UpdatableMixin):

    _format: Optional[AudioFormat] = field(default=None, init=False)
    _format_orig: Optional[AudioFormat] = field(default=None, init=False)
    _duration: Optional[float] = field(default=None, init=False)
    _channels: Optional[int] = field(default=None, init=False)
    _layout: Optional[list] = field(default=None, init=False)
    _bitrate: Optional[int] = field(default=None, init=False)
    _bitdepth: Optional[int] = field(default=None, init=False)
    _samplerate: Optional[int] = field(default=None, init=False)
    _dialnorm: Optional[int] = field(default=None, init=False)
    _parser: Optional[AudioProcessor] = field(default=None, init=False)

    def __post_init__(self) -> None:
        ...

    @property
    def format(self) -> Optional[AudioFormat]:
        return self._format

    @format.setter
    def format(self, value: Optional[Union[AudioFormat, str]]) -> None:
        if isinstance(value, str):
            value = AudioFormat.by_alias(Format.to_str(value, True), self._format)
        self._format = value

    @property
    def format_orig(self) -> Optional[AudioFormat]:
        return self._format_orig

    @format_orig.setter
    def format_orig(self, value: Optional[Union[AudioFormat, str]]) -> None:
        if isinstance(value, str):
            value = AudioFormat.by_alias(Format.to_str(value, True), self._format_orig)
        self._format_orig = value

    @property
    def duration(self) -> Optional[float]:
        return self._duration

    @duration.setter
    def duration(self, value: Optional[Union[str, float, int]]) -> None:
        self._duration = Format.to_float(value=value, precision=3)

    @property
    def channels(self) -> Optional[int]:
        return self._channels

    @channels.setter
    def channels(self, value: Optional[Union[str, int]]) -> None:
        if ch := len(self.layout):
            self._channels = len(self._layout)
        else:
            self._channels = Audio.get_num_channels(value)

    @property
    def layout(self) -> list:
        return self._layout or []

    @layout.setter
    def layout(self, value: Optional[str] = '') -> None:
        self._layout = cl.dolby_channels if (cl := AudioChannelLayout.get_by_alias(value)) \
            else AudioChannelName.convert_codes(value)

    @property
    def bitrate(self) -> Optional[int]:
        return self._bitrate

    @bitrate.setter
    def bitrate(self, value: Optional[Union[str, int]]) -> None:
        self._bitrate = Format.to_int(value)

    @property
    def bitdepth(self) -> Optional[int]:
        return self._bitdepth

    @bitdepth.setter
    def bitdepth(self, value: Optional[Union[str, int]]) -> None:
        self._bitdepth = (24 if self.format == AudioFormat.DTS_CORE else Format.to_int(value))

    @property
    def samplerate(self) -> Optional[int]:
        return self._samplerate

    @samplerate.setter
    def samplerate(self, value: Optional[Union[str, int]]) -> None:
        self._samplerate = Format.to_sample_rate(value)

    @property
    def dialnorm(self) -> Optional[int]:
        return self._dialnorm

    @dialnorm.setter
    def dialnorm(self, value: Optional[Union[str, int]]) -> None:
        self._dialnorm = Format.to_int(value)

    @property
    def parser(self) -> Optional[AudioProcessor]:
        return self._parser

    @parser.setter
    def parser(self, value: Optional[Union[str, AudioProcessor]]) -> None:
        self._parser = value if isinstance(value, AudioProcessor) else \
            (AudioProcessor.by_class_name(value) or AudioProcessor.by_name(value))

    def as_dict(self) -> Dict[str, Optional[Union[str, int, float]]]:
        """Return normalized audio metadata as dictionary."""
        return {
            "format": (self.format.name if self.format else None),
            "format_orig": (self.format_orig.name if self.format_orig else None),
            "duration": self.duration,
            "channels": str(self.channels),
            "layout": " ".join(self.layout),
            "bitrate": self.bitrate,
            "bitdepth": self.bitdepth,
            "samplerate": self.samplerate,
            "dialnorm": self.dialnorm,
            "parser": self.parser.class_name
        }
