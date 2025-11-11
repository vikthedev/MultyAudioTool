from dataclasses import dataclass, field
from pathlib import Path
from subprocess import Popen
from typing import Optional, Union, Dict, List, Tuple

from lib.base.AudioFormat import AudioFormat
from lib.data import LogData, AudioInfoData, InArgumentsData, ConversionData, UpdatableMixin


@dataclass
class ContextData(UpdatableMixin):

    in_arg: InArgumentsData = field(default=None, init=False)
    conv_params: Optional[ConversionData] = field(default=None, init=False)

    # log: LogData = field(init=False, default_factory=LogData)
    # log: LogData = field(default=_shared_log, init=False)
    log: LogData = field(default=None, init=False)
    # log lasy creation
    # _log: Optional[LogData] = field(default=None, init=False, repr=False)

    _file_in: Optional[Union[str, Path, Popen]] = field(default=None, init=False, repr=False)
    _file_out: Optional[Union[str, Path, Popen]] = field(default=None, init=False, repr=False)
    _audio_info: Optional[AudioInfoData] = field(default=None, init=False, repr=False)
    _channels_out: List[Tuple[int, str]] = field(default=None, init=False, repr=False)

    def __post_init__(self):
        # self.log = _shared_log
        self.in_arg = InArgumentsData()
        self.conv_params = ConversionData()
        self.log = LogData()

    # ------------------------------------------------------------------ #
    #                             Properties                             #
    # ------------------------------------------------------------------ #
    @property
    def channels_out(self) -> Optional[List[Tuple[int, str]]]:
        return self._channels_out or None

    @channels_out.setter
    def channels_out(self, value: Optional[Union[str, List[str]]]) -> None:
        if isinstance(value, str):
            value = value.split(" ")
        self._channels_out = [
            (cid, cname)
            for cid, cname in enumerate(self.conv_params.layout)
            if not value or cname in value
        ]

    @property
    def file_in(self) -> Optional[Union[Path, Popen]]:
        return self._file_in or self.in_arg.file_in or None

    @file_in.setter
    def file_in(self, value: Union[str, Path, Popen]) -> None:
        if not value:
            return
        if not isinstance(value, Popen):
            self.file_out = value
        if isinstance(value, str):
            value = Path(value).absolute()
        self._file_in = value

    @property
    def file_out(self) -> Optional[Union[Path, Popen]]:
        return self._file_out or self.in_arg.file_out or None

    @file_out.setter
    def file_out(self, value: Union[str, Path, Popen]) -> None:
        if isinstance(value, str):
            value = Path(value).absolute()
        if isinstance(value, Path):
            value = value.with_suffix(AudioFormat.WAV.suffix) if value else self.file_out
        self._file_out = value

    @property
    def file_out_raw(self) -> Path:
        return self.file_out.with_suffix(AudioFormat.RAW.suffix)

    @property
    def file_out_info(self) -> Path:
        return self.file_out.with_suffix(".info")

    # ------------------------------------------------------------------ #
    #                        Lazy-init Properties                        #
    # ------------------------------------------------------------------ #
    #@property
    #def log(self) -> LogData:
    #    """Lazy-init."""
    #    if self._log is None:
    #        self._log = LogData()
    #    return self._log

    @property
    def audio_info(self) -> AudioInfoData:
        """Lazy-init."""
        if self._audio_info is None:
            self._audio_info = AudioInfoData()
        return self._audio_info

    @audio_info.setter
    def audio_info(self, value: Optional[AudioInfoData]) -> None:
        self._audio_info = value

    def as_dict(self) -> Dict[str, str]:
        return self.__dict__
