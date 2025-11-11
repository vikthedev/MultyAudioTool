from pathlib import Path
from typing import Optional, Dict, Any

from lib.InArguments import InArguments
from lib.Init import Init
from lib.data import ContextData
from lib.proc import BaseAudioProcessor
from lib.utils import center_print, line_print


class Pipeline:
    context: ContextData

    def __int__(self):
        init_data = Init().data
        self.context = ContextData()

    def run(self, in_arg: Optional[Dict[str, Any]]):
        # get CLI params
        InArguments(self.context).parse(in_arg)

        # if we found previously parsed then we use it
        if self.context.file_out_raw.is_file():
            self.context.file_in = self.context.file_out_raw
        elif not self.context.file_in.is_file():
            center_print(f"ERROR: File not found", "red")
            line_print()
            return

        line_print()
        center_print(f"{self.context.file_in.name}", "yellow")
        line_print()

        pipeline = {'extracted': False, 'changed': False, 'saved': False}

        # get file audio info
        BaseAudioProcessor.parse(self.context)

        # start extracting
        pipeline['extracted'] = BaseAudioProcessor.extract(self.context) == 0

        # start converting
        pipeline['changed'] = BaseAudioProcessor.change(self.context) == 0

        # save
        pipeline['saved'] = BaseAudioProcessor.save(self.context) == 0