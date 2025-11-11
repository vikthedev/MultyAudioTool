from argparse import ArgumentParser
from pathlib import Path
from typing import Optional, Dict, Any

from lib.base import AudioChannelLayout

from lib.data import ContextData
from lib.utils import ArgTypes, line_print, center_print


class InArguments:
    context: ContextData

    def __init__(self, context: ContextData) -> None:
        self.context = context

    @staticmethod
    def _add_arguments(parser: ArgumentParser):
        # Input/output
        parser.add_argument('-i', dest="file_in", required=True, metavar='FILENAME',
                            type=ArgTypes.parse_existing_path,
                            help='Path to source file')
        parser.add_argument('-o', dest="file_out", metavar='FILENAME',
                            type=ArgTypes.parse_optional_path,
                            help='Path to output base file')
        # Audio options
        parser.add_argument('-cl', dest="layout", metavar='LAYOUT',
                            type=str, default='ATMOS', choices=AudioChannelLayout.get_selectable_list(),
                            help='Output channel layout')
        parser.add_argument('-cf', dest="channels_out", metavar='CHANNELS',
                            type=ArgTypes.parse_channels_filter, default=[],
                            help='Output channel filter (comma separated)')
        parser.add_argument('-gain', dest="gain", type=ArgTypes.parse_gain, default=None,
                            help="Gain audio volume (db)")
        # parser.add_argument('-b', dest="bitdepth", type=int, choices=[16, 24, 32], default=24,
        #                     help='Encoding bitdepth')
        parser.add_argument('-t', dest="duration", metavar='duration', type=int, default=None,
                            help='Transcode "duration" seconds of audio')
        parser.add_argument('-delay', dest="delay", type=ArgTypes.parse_delay, default=0,
                            metavar='POSITION(s)',
                            help=(
                                "Add silence at start (positive) or trim start (negative).\n\n"
                                "POSITION can be:\n"
                                "  - Float or integer followed by 's' to indicate seconds (e.g., 1.5s)\n"
                                "  - Integer without 's' to indicate samples (e.g., 3000)\n\n"
                                "Default: 0 (no delay).\n\n"
                                "Examples:\n"
                                "  --delay 1.5s   => add 1.5 sec of silence\n"
                                "  --delay -3s    => trim 3 sec\n"
                                "  --delay 3000   => add 3000 samples of silence\n"
                                "  --delay -1500  => trim 1500 samples"
                            ))

        parser.add_argument('--dee-delay', dest="dee_ac3_delay",
                            nargs='?', const=True, default=False, type=ArgTypes.parse_bool,
                            help='DME/DEE AC3 delay fix '
                                 '(trim 256 samples or 5 ms at the beginning for further AC3 encoding with DME/DEE)')
        parser.add_argument('--no-number', dest="no_numbered",
                            # action='store_true'
                            nargs='?',  # value is optional
                            const=True,  # if used without value -> True
                            default=False,  # if not used at all -> False
                            type=ArgTypes.parse_bool,  # if value is provided -> parse it
                            help='Do not use numbers in output channel names (bool)',
                            )
        parser.add_argument('--keep-raw', dest="keep_raw",
                            nargs='?', const=True, default=False, type=ArgTypes.parse_bool,
                            help='Keep raw/intermediate file')
        parser.add_argument('--show-errors', dest="show_errors",
                            nargs='?', const=True, default=False, type=ArgTypes.parse_bool,
                            help='Show command error log')

    def parse(self, in_arg: Optional[Dict[str, Any]]) -> None:
        if not in_arg:
            parser = ArgumentParser()
            self._add_arguments(parser)
            in_arg = vars(parser.parse_args())
        self.context.in_arg.update(in_arg)
