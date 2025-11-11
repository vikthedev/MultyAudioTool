import re
import sys
import time
from subprocess import Popen
from typing import Dict, Any, Optional, List, Union

from lib.base.AudioFormat import AudioFormat
from lib.utils import Format, center_print, Proc, ctext
from lib.proc import BaseAudioProcessor


class FfMpeg(BaseAudioProcessor):

    def get_audio_info(self) -> Dict[str, Any]:
        ...

    def extract_audio(self):
        ...

    def change_audio(self):
        ...

    def save_audio(self):
        if not self.context.channels_out:
            center_print(f"Selected channels are not presented in audio.", "red")
            Proc.terminate_process(self.context.file_out)
            return -1

        log = self.context.log

        log.update({
            "updated_at": time.time(),
            "processed_num": 0,
            "total_num": self.context.audio_info.duration or 0,
            "percents_done": 0,
            "stderr": [],
            "output_files": [
                self.context.file_out.with_suffix(
                    f".{cname}.wav" if self.context.in_arg.no_numbered else f".{str(cid + 1).zfill(2)}_{cname}.wav"
                )
                for cid, cname in self.context.channels_out
            ]
        })

        if self.context.in_arg.duration and (log.total_num == 0 or self.context.in_arg.duration < log.total_num):
            log.total_num = self.context.in_arg.duration

        process: Optional[Popen] = None

        try:
            process = Proc.run_cmd(
                cmd=self._save_cmd(),
                stdin=self.context.file_in,
                binary_out=False,
                capture_stdout=True,
                merge_stderr=True,
                close_stdin=True
            )
            for line in process.stdout:
                line = line.rstrip()
                if seconds_passed := self._parse_output_line(line):
                    log.processed_num = seconds_passed
                    if seconds_passed > log.total_num:
                        log.total_num = seconds_passed
                    log.percents_done = (log.processed_num / log.total_num) * 100
                    self.progress_bar_log_out("Saving channels...")
                elif line:
                    log.stderr.append(line)

            # bug fix in duration log in FFMPEG 6.x
            # if not len(log.stderr) and log.processed_num and log.processed_num < log.total_num:
            log.processed_num = log.total_num
            log.percents_done = 100
            self.progress_bar_log_out("Saving channels...")

            process.wait()
            ret_code = process.returncode
        except (KeyboardInterrupt, RuntimeError, OSError):
            Proc.handle_interrupt(process, self.context.file_in, process_name=self.processor.class_name)
            ret_code = -1

        return ret_code

    @classmethod
    def _parse_output_line(cls, line: str) -> Optional[float]:
        """Parse FFmpeg progress line."""
        result: Optional[float] = None
        if line:
            match = re.search(r"time=(\d+:\d+:\d+\.\d+)", line)
            if match:
                result = Format.to_seconds(match.group(1))
        return result

    # -------------- SAVE COMMAND ---------------
    def _save_cmd(self) -> List[Optional[Union[int, float, str]]]:
        """Build FFmpeg command for channel encoding."""
        context = self.context
        params = self.context.conv_params
        in_arg = self.context.in_arg

        cmd: list = [
            self.processor.path.as_posix(),
            "-hide_banner", "-loglevel", "error", "-stats",
            "-f", "s24le" if params.bitdepth == 24 else "f32le",
            "-ar", str(params.samplerate),
            "-ac", str(params.num_channels)
        ]
        if in_arg.duration:
            cmd.extend(["-t", str(in_arg.duration)])

        cmd.extend(["-i", "-"])

        cmd.extend([
            "-filter_complex",
            f'{";".join(f"[0:a]channelmap={cid}[{cname}]" for cid, cname in context.channels_out)}',
            *[
                item
                for cid, cname in context.channels_out
                for item in [
                    "-map", f"[{cname}]",
                    "-c:a", "pcm_s24le" if in_arg.bitdepth == 24 else "pcm_f32le",
                    "-y", str(context.file_out.with_suffix(
                        f".{cname}.wav" if in_arg.no_numbered else f".{str(cid + 1).zfill(2)}_{cname}.wav"))
                ]
            ]
        ])

        return cmd


