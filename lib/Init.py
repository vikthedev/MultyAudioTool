import atexit
import weakref
from pathlib import Path

from typing import Optional, Dict

from lib.base.AudioProcessor import AudioProcessor
from lib.utils import IO


# noinspection PyProtectedMember
class Init:
    PROJECT_NAME = "MuAT"
    BIN_PATH = "../bin"
    data: Dict[str, dict]
    _ini_file_name: Path

    def __init__(self, ini_file_name: Optional[str] = None):
        self._active = True
        self._ini_file_name = IO.absolute_path(ini_file_name or f"{self.PROJECT_NAME.lower()}.ini", allow_system_path=False)
        self.data = self.get_actual_data()
        # week reference
        atexit.register(Init._on_exit, weakref.ref(self))

    def get_actual_data(self) -> Dict[str, dict]:
        """
        Return a dictionary of all AudioProcessor paths updated from the ini file.
        Enum members are updated if the path exists; additional ini entries are included.
        """
        ini_data = IO.read_ini(file=self._ini_file_name, flat=False) or {}

        procs = ini_data.get('PROCESSOR', {})

        # update AudioProcessor paths from ini file
        for name, path in procs.items():
            member: AudioProcessor = getattr(AudioProcessor, name, None)
            if member:
                member.path = path

        # update ini_data for further saving
        data = AudioProcessor.paths(absolute=False)
        for key, value in procs.items():
            if key not in data:
                data[key] = value
        ini_data['PROCESSOR'] = data

        return ini_data

    def __del__(self):
        if self._active:
            self.__finish__()

    @staticmethod
    def _on_exit(ref):
        obj = ref()
        if obj and obj._active:
            obj.__finish__()

    def __finish__(self):
        IO.write_ini(file=self._ini_file_name, params=self.data)
        self._active = False


