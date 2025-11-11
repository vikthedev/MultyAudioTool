import re
from dataclasses import field, dataclass, fields
from typing import Optional, Union, Dict, Any, List

from lib.base import AudioFormat
from lib.data import UpdatableMixin
from lib.utils import Format, Audio


@dataclass
class ConversionData(UpdatableMixin):
    _delay: int = field(default=0, init=False, repr=False)
    _gain: int = field(default=0, init=False, repr=False)
    _num_channels: Optional[int] = field(default=None, init=False, repr=False)
    _bitdepth: int = field(default=24, init=False, repr=False)
    _samplerate: int = field(default=48000, init=False, repr=False)
    _format: str = field(default='raw', init=False, repr=False)
    _layout: List[str] = field(default=None, init=False, repr=False)

    def __post_init__(self):
        ...

    @property
    def delay(self) -> int:
        return self._delay

    @delay.setter
    def delay(self, value: int) -> None:
        self._delay = Format.to_int(value, default=0)

    @property
    def gain(self) -> int:
        return self._gain

    @gain.setter
    def gain(self, value: int) -> None:
        self._gain = Format.to_int(value, default=0)

    @property
    def num_channels(self) -> int:
        return self._num_channels

    @num_channels.setter
    def num_channels(self, value: int) -> None:
        value = Format.to_int(value, default=0)
        self._num_channels = value if 0 < value <= 16 else 0

    @property
    def bitdepth(self) -> int:
        return self._bitdepth

    @bitdepth.setter
    def bitdepth(self, value: int) -> None:
        value = Format.to_int(value, default=32)
        self._bitdepth = value if value in [32, 24, 16] else 32

    @property
    def samplerate(self) -> int:
        return self._samplerate

    @samplerate.setter
    def samplerate(self, value: Union[int, str]) -> None:
        self._samplerate = Format.to_sample_rate(value, 48000)

    @property
    def format(self) -> str:
        return self._format

    @format.setter
    def format(self, value: Union[str, AudioFormat]) -> None:
        if isinstance(value, AudioFormat):
            value = value.suffix[1::].lower()
        value = str(value)
        if value == 'pcm':
            value = 'raw'
        self._format = value

    @property
    def layout(self) -> List[str]:
        return self._layout or []

    @layout.setter
    def layout(self, value: Optional[Union[str, List[str]]]) -> None:
        self._layout = Audio.normalize_layout_codes(value, just_split=True)

    def as_dict(self) -> Dict[str, Optional[Union[str, int, float]]]:
        """Return normalized conversion parameters as dictionary."""
        return {
            "delay": self.delay,
            "gain": self.gain,
            "num_channels": self.num_channels,
            "bitdepth": self.bitdepth,
            "samplerate": self.samplerate,
            "format": self.format,
            "layout": " ".join(self.layout)
        }
