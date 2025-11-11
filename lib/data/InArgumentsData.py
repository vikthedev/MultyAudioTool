import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Union

from lib.base.AudioFormat import AudioFormat
from lib.base import AudioChannelLayout, AudioChannelName
from lib.data import UpdatableMixin
from lib.utils import Format


@dataclass
class InArgumentsData(UpdatableMixin):
    # ---------------------------
    # Typed attributes
    # ---------------------------

    gain: Optional[int] = None
    no_numbered: bool = False
    bitdepth: int = 24
    delay: int = 0
    keep_raw: bool = False
    show_errors: bool = False
    dee_ac3_delay: bool = False

    # ---------------------------
    # Used by setter/getter
    # ---------------------------
    _layout: list = field(default=None, init=False)
    _file_in: Optional[Union[str, Path]] = field(default=None, init=False, repr=False)
    _file_out: Optional[Union[str, Path]] = field(default=None, init=False, repr=False)
    _duration: Optional[int] = field(default=None, init=False, repr=False)
    _channels_out: Optional[List[str]] = field(default=None, init=False, repr=False)

    def __post_init__(self):
        ...

    @property
    def file_in(self) -> Optional[Path]:
        return self._file_in

    @file_in.setter
    def file_in(self, value: Union[str, Path]) -> None:
        if not value:
            return
        self.file_out = value
        if isinstance(value, str):
            value = Path(value).absolute()
        self._file_in = value

    @property
    def file_out(self) -> Optional[Path]:
        return self._file_out

    @file_out.setter
    def file_out(self, value: Union[str, Path]) -> None:
        if isinstance(value, str):
            value = Path(value)
        if value and value.exists() and not value.is_file():
            value = (value / (self._file_in.with_suffix(AudioFormat.WAV.suffix)).name)
        self._file_out = value.with_suffix(AudioFormat.WAV.suffix).absolute() if value \
            else self.file_in.with_suffix(AudioFormat.WAV.suffix)

    @property
    def layout(self) -> list:
        return self._layout

    @layout.setter
    def layout(self, value: Optional[str] = '') -> None:
        value = value or "ATMOS"
        if cl := AudioChannelLayout.get(value):
            self._layout = cl.dolby_channels
        else:
            self._layout = AudioChannelName.convert_codes(value)

    @property
    def duration(self) -> int:
        return self._duration

    @duration.setter
    def duration(self, value: Optional[int] = '') -> None:
        self._duration = Format.to_int(value, min_value=0)

    @property
    def channels_out(self) -> Optional[List[str]]:
        return self._channels_out or None

    @channels_out.setter
    def channels_out(self, value: Optional[Union[str, List[str]]]) -> None:
        self._channels_out = AudioChannelName.convert_codes(value) if value else None
