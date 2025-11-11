import sys
from subprocess import Popen
from typing import Dict, Any, List, Optional, Union

from lib.base import AudioConverterDelay
from lib.data import ConversionData
from lib.proc import BaseAudioProcessor
from lib.utils import Proc, Audio


class SoX(BaseAudioProcessor):

    def get_audio_info(self) -> Dict[str, Any]:
        ...

    def extract_audio(self):
        ...

    def change_audio(self):
        process: Optional[Popen] = None
        try:
            process = Proc.run_cmd(
                cmd=self._change_cmd(),
                stdin=self.context.file_in,
                binary_out=True,
                capture_stdout=True
            )
            self.context.file_in = process
            ret_code = process.returncode

        except (KeyboardInterrupt, RuntimeError, OSError) as e:
            Proc.handle_interrupt(process, process_name=self.processor.class_name)
            ret_code = -1

        return ret_code

    # -------------- CHANGE COMMAND ---------------
    def _change_cmd(self) -> List[Optional[Union[int, float, str]]]:
        """Build SoX command for PCM processing."""
        params: ConversionData = self.context.conv_params

        cmd: list = [
            self.processor.path.as_posix(),
            "-q",  # Run in quiet mode
            "-V1",  # Only error messages are shown.
            "--ignore-length",  # Override an (incorrect) audio length given in an audio file’s header.
        ]

        # input audio file format
        cmd.extend([
            "-b", params.bitdepth,  # bit depth
            "-e", "floating-point" if params.bitdepth == 32 else "signed-integer",  # audio encoding
            "-L"  # 'little endian' byte-order
        ])

        # Gives the sample rate in Hz
        cmd.extend(["-r", params.samplerate])

        # The number of audio channels
        cmd.extend(["-c", params.num_channels])

        # set the input file format
        cmd.extend(["-t", params.format])

        if isinstance(self.context.file_in, Popen):
            # Get from stdin
            cmd.append("-")
        else:
            # Get from file
            cmd.append(self.context.file_in.as_posix())

        # This may reduce processing time
        cmd.append("--multi-threaded")

        # set the output format
        cmd.extend(["-t", params.format])

        # Disable automatic dither
        cmd.append('-D')

        # convert bitdepth (s24le!)
        cmd.extend([
            "-b", self.context.in_arg.bitdepth,  # bit depth
            "-e", "floating-point" if self.context.in_arg.bitdepth == 32 else "signed-integer",
            "-L"  # 'little endian' byte-order
        ])
        # overrides audio info for further processing
        self.context.conv_params.bitdepth = self.context.in_arg.bitdepth

        # Don’t prompt before overwriting an existing file
        # cmd.append('--clobber')
        # Put to stdout
        cmd.append('-')

        # audio conversions
        delay = (params.delay +
                 self.context.in_arg.delay +
                 (AudioConverterDelay.dee_AC3.value if self.context.in_arg.dee_ac3_delay else 0))
        if delay > 0:
            cmd.extend(["pad", f"{delay}s"])
        elif delay < 0:
            cmd.extend(["trim", f"{abs(delay)}s"])

        if gain := (self.context.in_arg.gain or params.gain):
            cmd.extend(["gain", gain - 0.5])

        if remix := Audio.indexes_remix_dts_to_dolby(params.layout, index_base=1):
            cmd.append("remix")
            cmd.extend(remix)
            params.layout = Audio.names_remix_dts_to_dolby(params.layout)

        return cmd

    def save_audio(self):
        ...
