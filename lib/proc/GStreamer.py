import re
import sys
import time
from subprocess import Popen
from typing import Dict, Any, List, Optional, Union

from lib.base import AudioConverterDelay, AudioChannelLayout
from lib.base.AudioFormat import AudioFormat
from lib.utils import Proc, IO
from lib.proc import BaseAudioProcessor


class GStreamer(BaseAudioProcessor):
    def get_audio_info(self) -> Dict[str, Any]:
        ...

    def extract_audio(self):
        if isinstance(self.context.file_in, Popen):
            return None

        log = self.context.log

        log.update({
            "updated_at": time.time(),
            "processed_num": 0,
            "total_num": self.context.audio_info.duration or 0,
            "percents_done": 0,
            "stderr": [],
            "output_files": [self.context.file_out_raw, self.context.file_out_info]
        })

        if self.context.in_arg.duration and (log.total_num == 0 or self.context.in_arg.duration < log.total_num):
            log.total_num = self.context.in_arg.duration

        process: Optional[Popen] = None

        try:
            process = Proc.run_cmd(
                cmd=self._extract_cmd(),
                stdin=self.context.file_in,
                binary_out=False,
                capture_stdout=True,
                merge_stderr=True,
                close_stdin=True
            )
            # GSTreamer cannot send data to STDOUT PIPE in Windows. So only to file
            # self.context.file_out_raw = process
            for line in process.stdout:
                line = line.rstrip()
                seconds_passed, estimated_duration, percents_done = self._parse_output_line(line)
                if seconds_passed is not None and estimated_duration is not None and percents_done is not None:
                    if not log.total_num and estimated_duration:
                        log.total_num = estimated_duration
                    if seconds_passed:
                        log.processed_num = seconds_passed
                        if seconds_passed > log.total_num:
                            log.total_num = seconds_passed
                    log.percents_done = percents_done if not self.context.audio_info.duration \
                        else (log.processed_num / log.total_num) * 100

                    self.progress_bar_log_out(f"Extracting ATMOS channels...")

                    # In case Dolby GSTreamer does not allow set duration by param
                    # terminate STOP PIPELINE WHEN max duration reached
                    if self.context.in_arg.duration and seconds_passed >= self.context.in_arg.duration:
                        try:
                            process.terminate()
                            process.returncode = 0
                            break
                        except PermissionError:
                            pass
                elif line:
                    log.stderr.append(line)

            process.wait()

            ret_code = process.returncode

            # Save track length for later progress (non-critical)
            if not self.context.audio_info.duration:
                self.context.audio_info.duration = log.processed_num

            self.context.conv_params.update({
                'num_channels': 16,
                'bitdepth': 32,
                'samplerate': 48000,
                'delay': AudioConverterDelay.get(self.processor, self.context.audio_info.format, AudioFormat.RAW),
                'layout': AudioChannelLayout.get('atmos').dolby_channels
            })

        except (KeyboardInterrupt, RuntimeError, OSError):
            Proc.handle_interrupt(process, process_name=self.processor.class_name)
            ret_code = -1

        return ret_code

    @classmethod
    def _parse_output_line(cls, line: str) -> Optional[List[float]]:
        """Parse GStreamer progress line."""
        result: Optional[List[Optional[float]]] = [None, None, None]
        if line and not any(x in line for x in ["Setting pipeline", "PREROLLING", "PREROLLED", "PLAYING", "New clock"]):
            if "progressreport" in line:
                match = re.search(r"(\d+)\s*/\s*(\d+)\s*seconds\s*\(\s*([\d,\\.]+)\s*%\)", line)
                if match:
                    seconds_passed = float(match.group(1))
                    estimated_duration = float(match.group(2))
                    percent_done = float(match.group(3).replace(",", "."))
                    result = [seconds_passed, estimated_duration, percent_done]
        return result

    # -------------- EXTRACT COMMANDS ---------------
    def _extract_cmd(self) -> List[Optional[Union[int, float, str]]]:
        """Build GStreamer command for TrueHD input."""

        cmd: list = [
            self.processor.path.as_posix(),
            "-q", "--no-position",
            "--gst-plugin-path", (self.processor.path.parent / "gst-plugins").as_posix(),
            "--gst-debug=progressreport:5",
            "filesrc", f'location="{self.context.file_in.as_posix()}"',

        ]

        if self.context.audio_info.format == AudioFormat.TRUEHD_ATMOS:
            cmd.extend(["!", "dlbtruehdparse", "align-major-sync=false",
                        "!", "dlbaudiodecbin", "truehddec-presentation=16"])
            # "truehddec-drc-mode=0",
        else:
            cmd.extend(['!', 'dlbac3parse',
                        '!', 'dlbaudiodecbin', 'ac3dec-drc-suppress=true', 'ac3dec-drop-delay=true'])

        cmd.append("out-ch-config=20")

        # Dolby GSTreamer does not allow set duration by param
        # if self.context.in_arg.duration:
        #     cmd.extend(["!", f"identity", f"eos-after={int(self.context.in_arg.duration * 1e9)}"])

        cmd.extend([
            "!", f"audio/x-raw,format=F32LE,rate=48000,channels=16",
            "!", "progressreport", "update-freq=1", "silent=false",
            "!", "filesink", f'location="{self.context.file_out_raw.as_posix()}"'
        ])

        return cmd

    def change_audio(self):
        ...

    def save_audio(self):
        ...
