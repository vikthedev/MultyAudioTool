import sys
import time
from abc import ABC, abstractmethod
from subprocess import Popen
from typing import Any, Dict, Optional

from lib.base.AudioProcessor import AudioProcessor
from lib.base import AudioChannelLayout, AudioFormat
from lib.data import ContextData

import lib.proc
from lib.proc import BaseAudioProtocol

from lib.utils import bprint, ctext, Format, tprint, center_print, line_print, IO, cprint, error_print


class BaseAudioProcessor(ABC):
    processor: AudioProcessor
    context: ContextData

    def __init__(self, context: Optional[ContextData] = None):
        try:
            self.processor = AudioProcessor.by_class_name(self.__class__.__name__)
        except AttributeError as e:
            error_print(str(e), code=1)

        self.context = context

    @abstractmethod
    def get_audio_info(self):
        ...

    def on_before_get_audio_info(self):
        self.header_log_out(f"Getting audio info by {self.processor.class_name}...", block_height=1, rows_up=0)

    def on_after_get_audio_info(self, result: Optional = None):
        # self.log(text=
        #         ctext(f"[{Format.to_human_time(time.time() - self.context.log.created_at)}]", "blue") +
        #         " >> " +
        #         ctext(f"{self.processor.class_name} Finished.", color="white"), rows_up=1, fin=False)

        if isinstance(result, dict) and result:
            # data.format_orig = data.format_orig or data.format
            if not result.get('parser'):
                result["parser"] = self.processor
            self.context.audio_info.update(result)
            # time.sleep(0.5)
            self.audio_info_log(self.context)
            line_print()
        elif result == -1:
            sys.exit(1)

    @abstractmethod
    def extract_audio(self):
        ...

    def on_before_extract_audio(self):
        self.header_log_out("Extracting audio.", rows_up=0)

        if self.context.file_out_info.is_file() and self.context.audio_info.format == AudioFormat.RAW:
            self.context.conv_params.update(IO.read_ini(self.context.file_out_info, section="CONVERSION"))

    def on_after_extract_audio(self, result: Optional = None):
        if result == 0:
            self.header_log_out("Extracted.")

            self.context.conv_params.update({
                'format': AudioFormat.RAW,
                'gain': (31 + self.context.audio_info.dialnorm) if self.context.audio_info.dialnorm else 0
            })
            if not self.context.conv_params.layout:
                self.context.conv_params.layout = self.context.audio_info.layout

            self.context.file_in = self.context.file_out_raw

            if (not isinstance(self.context.file_out, Popen)
                    and self.context.audio_info.format is not None
                    and self.context.audio_info.format != AudioFormat.RAW):
                IO.write_ini(self.context.file_out_info, params={
                    "MEDIAINFO": self.context.audio_info.as_dict(),
                    "CONVERSION": self.context.conv_params.as_dict()
                })

        elif result is not None:
            IO.delete_files(self.context.log.output_files)
            if result != -1:
                error_print(f"{self.processor.class_name} failed with code {result}")
                if self.context.in_arg.show_errors and self.context.log.stderr:
                    cprint('\n'.join(self.context.log.stderr), 'darkgray')
            sys.exit(abs(result))
        return result

    @abstractmethod
    def change_audio(self):
        ...

    def on_before_change_audio(self):
        self.header_log_out(f"Processing audio...")

    def on_after_change_audio(self, result: Optional = None):
        self.context.channels_out = self.context.in_arg.channels_out
        return result

    @abstractmethod
    def save_audio(self):
        ...

    def on_before_save_audio(self):
        ...

    def on_after_save_audio(self, result: Optional = None):
        if result == 0:
            self.header_log_out("Channels saved & extracted.", fin=True)

            if not self.context.in_arg.keep_raw:
                IO.delete_files([self.context.file_out_raw, self.context.file_out_info])

        elif result is not None:
            IO.delete_files(self.context.log.output_files)
            if result != -1:
                error_print(f"{self.processor.class_name} failed with code {result}")
                if self.context.in_arg.show_errors and self.context.log.stderr:
                    cprint('\n'.join(self.context.log.stderr), 'darkgray')
            sys.exit(abs(result))
        return result

    # ------------------------------------------------------------- #
    #                             RUNNERS                           #
    # ------------------------------------------------------------- #

    @classmethod
    def parse(cls, context: ContextData) -> Optional[int]:
        if isinstance(context.file_in, Popen):
            return 1

        frmt: AudioFormat = AudioFormat.by_magic_bytes(context.file_in)
        if frmt is None:
            error_print("Unknown source file format", 1)
        if not frmt.parser:
            error_print(f"No available parser found for format {frmt.alias}", 1)

        process_cls: BaseAudioProtocol = cls.get_audio_protocol(frmt.parser, context)
        process_cls.on_before_get_audio_info()
        process_cls.on_after_get_audio_info(process_cls.get_audio_info())

        return 0

    @classmethod
    def extract(cls, context: ContextData) -> Optional[int]:

        if not context.audio_info.format.converter or not context.audio_info.format.converter.available:
            error_print(f"No available converter found for format {context.audio_info.format.alias}", 1)

        process_cls: BaseAudioProtocol = cls.get_audio_protocol(context.audio_info.format.converter, context)
        process_cls.on_before_extract_audio()
        return process_cls.on_after_extract_audio(process_cls.extract_audio())

    @classmethod
    def change(cls, context: ContextData):
        process_cls: BaseAudioProtocol = cls.get_audio_protocol(AudioProcessor.sox, context)
        process_cls.on_before_change_audio()
        return process_cls.on_after_change_audio(process_cls.change_audio())

    @classmethod
    def save(cls, context: ContextData):
        process_cls: BaseAudioProtocol = cls.get_audio_protocol(AudioProcessor.ffmpeg, context)
        process_cls.on_before_save_audio()
        return process_cls.on_after_save_audio(process_cls.save_audio())

    # ------------------------------------------------------------- #
    #                             HELPERS                           #
    # ------------------------------------------------------------- #
    @staticmethod
    def get_audio_protocol(ap: AudioProcessor, context: ContextData) -> BaseAudioProtocol:
        cls = getattr(getattr(lib, "proc"), ap.class_name)
        if not isinstance(cls, type):
            sys.exit('No available processor!')
        return cls(context)

    @staticmethod
    def audio_info_log(context: ContextData):
        audio_info = context.audio_info

        center_print("AudioInfo{parser_used}{duration}".format(
            parser_used=f" got by {audio_info.parser.class_name}" if audio_info.parser else "",
            duration=f" ({Format.to_human_time(audio_info.duration, with_ms=True)})"
            if audio_info.duration else "",
        ), 'white')

        center_print("{format}{format_orig}{channels}{layout}{bitrate}{bitdepth}{samplerate}{dialnorm}".format(
            format=audio_info.format.alias,
            format_orig=f" ({audio_info.format_orig.alias})" if audio_info.format_orig else "",
            channels=f", {audio_info.channels} ch." if audio_info.channels else "",
            layout=f", {lt.alias}" if (lt := AudioChannelLayout.get_by_layout(audio_info.layout)) else "",
            bitrate=f", {audio_info.bitrate} kbps" if audio_info.bitrate else "",
            samplerate=f", {int(audio_info.samplerate / 1000)}kHz" if audio_info.samplerate else "",
            bitdepth=f", {audio_info.bitdepth} bits" if audio_info.bitdepth else "",
            dialnorm=f", dialnorm: {audio_info.dialnorm}" if audio_info.dialnorm else ""
        ), 'green')

    @staticmethod
    def log(text: Any, rows_up: int = 0, block_height: Optional[int] = None, fin: bool = False,
            clear_empty: bool = False):
        bprint(text=text, rows_up=rows_up, block_height=block_height, fin=fin, clear_empty=clear_empty)

    def header_log_out(self, text: str = "", block_height: Optional[int] = 3, rows_up: int = 2, fin: bool = False):
        self.log(text=
                 ctext(f"[{Format.to_human_time(time.time() - self.context.log.created_at)}]", "yellow") +
                 " >> " +
                 ctext(text, color="white"), block_height=block_height, rows_up=rows_up, fin=fin)

    def progress_bar_log_out(self, text: str = "", rows_up: int = 2, fin: bool = False):
        elapsed_total = Format.to_human_time(time.time() - self.context.log.created_at)
        elapsed = Format.to_human_time(time.time() - self.context.log.updated_at)
        processed = Format.to_human_time(self.context.log.processed_num)
        total = Format.to_human_time(self.context.log.total_num)

        intent = ""
        text = (
            intent +
            ctext(f"[{elapsed_total}]", "yellow") +
            " >> " +
            ctext(f"{text}", color="white"),
            intent +
            Format.progress_bar(self.context.log.percents_done),
            ctext(f" processed={processed} total={total}", "default"),

        )
        self.log(text=text, rows_up=rows_up, fin=fin, clear_empty=True)
