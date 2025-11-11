from dataclasses import dataclass, field
from pathlib import Path
from time import time
from typing import List

from lib.data import UpdatableMixin


@dataclass
class LogData(UpdatableMixin):
    created_at: float = field(init=False)
    updated_at: float = 0
    processed_num: float = 0
    total_num: float = 0
    percents_done: float = 0
    stderr: List[str] = field(init=False, default_factory=list)
    output_files: List[Path] = field(init=False, default_factory=list)

    def __post_init__(self):
        self.created_at = time()

# _shared_log = LogData()  # global log for all Contexts
