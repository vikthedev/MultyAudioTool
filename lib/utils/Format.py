import re
from typing import Optional, Any, Union, Iterable


class Format:
    @classmethod
    def to_float(cls,
                 value: Optional[Union[int, float, str]] = None,
                 precision: Optional[int] = None) -> Optional[float]:
        """Return float, treating very small numbers as zero."""
        if value is not None:
            value = cls.to_str(value)
            try:
                value = (float(value) if value and abs(float(value)) > 1e-9 else 0)
                if precision is not None:
                    value = round(value, precision)
            except (ValueError, TypeError):
                value = None
        return value

    @classmethod
    def to_int(cls,
               value: Optional[Union[int, float, str]] = None,
               default: Optional[int] = None,
               min_value: Optional[int] = None,
               max_value: Optional[int] = None) -> Optional[int]:
        """Return int or None if conversion fails."""
        if value is not None:
            value = cls.to_str(value)
            try:
                value = int(float(value))
                if ((min_value is not None and value < min_value) or
                        (max_value is not None and max_value < value)):
                    value = default
            except (ValueError, TypeError):
                value = None
        return value if value is not None else default

    @classmethod
    def to_bool(cls, value: Union[Any] = None) -> Optional[bool]:
        """Return bool or None if conversion fails."""
        normalized = str(value).strip().lower()
        return True if normalized in ('yes', 'true', '1') else False if normalized in ('no', 'false', '0') else None

    @staticmethod
    def to_str(value: Optional[Union[int, float, str]] = None, strip: bool = False,
               default: Optional[str] = None) -> Optional[str]:
        """Return stripped str."""
        if value is not None:
            try:
                value = re.sub(r'[\x00-\x1F\x7F]', '', str(value))
                if strip: value = value.strip()
            except (ValueError, TypeError):
                value = None
        return value if value is not None else default

    @staticmethod
    def to_tuple(obj: Optional[Union[Any, tuple, list, Iterable]]) -> tuple:
        """Ensure the input is returned as a tuple"""
        res = ()
        if obj is not None:
            res = tuple(obj) if isinstance(obj, Iterable) and not isinstance(obj, str) else (obj,)
        return obj if isinstance(obj, tuple) else res

    @classmethod
    def to_sample_rate(cls, value: Optional[Union[int, float, str]],
               default: Optional[int] = None) -> Optional[int]:
        """
        Parse a Sample Rate like '48kHz', '44.1k', '44100Hz', or 44100 (int) into Hz.

        - Accepts strings or numbers.
        - Supports kHz and Hz suffixes.
        - Interprets decimals (e.g. 44.1) as kHz.
        - Returns None if malformed or outside 10–100000 Hz range.
        """
        # Try to interpret numeric first
        if (v := cls.to_float(value)) is not None:
            value = int(v) if v.is_integer() else int(v * 1000)
        elif v := cls.to_str(value, True):
            match = re.search(
                r"^(?P<khz>\d{1,3}(?:\.\d{1,3})?)\s*k(?:hz)?|(?P<hz>\d{4,6})(?:\s*hz)?$",
                v, re.IGNORECASE,
            )
            if match:
                value = int(float(match.group("khz")) * 1000) if match.group("khz") else int(match.group("hz"))
            else:
                value = None
        # value = value if value and 10000 <= value <= 100000 else None
        value = value if value == 44100 or value == 48000 else default
        return value

    @staticmethod
    def to_seconds(human_time: Optional[str] = None) -> float:
        """Very simple method to convert HH:MM:SS.ms to seconds"""
        if human_time is None:
            return 0
        try:
            human_time, ms = human_time.split(".")
            ms = int(ms)
        except ValueError as e:
            ms = 0
        h, m, s = map(int, human_time.split(":"))
        return float(h * 3600 + m * 60 + s + ms / 1000)

    @staticmethod
    def to_human_time(seconds: Optional[float] = None, with_ms: bool = False) -> str:
        """Format seconds as HH:MM:SS.ms"""
        if seconds is None:
            return 'None'

        hh = int(seconds // 3600)
        mm = int((seconds % 3600) // 60)
        ss = int(seconds % 60)
        ms = f".{int((seconds % 1) * 1000):03d}" if with_ms else ""
        return f"{hh:02d}:{mm:02d}:{ss:02d}{ms}"

    # Matches only:
    #  - ANSI CSI:        ESC [ ... command
    _ANSI_CSI_RE = re.compile(r'\033\[[0-9;]*[A-Za-z]')

    @classmethod
    def strip_ansi(cls, s: str) -> str:
        """Returns text without ANSI CSI escape sequences and control characters."""
        # Fast removal of control characters
        s = (s.replace('\r', '')
             .replace('\n', '')
             .replace('\t', '')
             .replace('\b', '')
             .replace('\f', '')
             .replace('\v', ''))

        # Remove ANSI CSI sequences
        return cls._ANSI_CSI_RE.sub('', s)

    @staticmethod
    def colorize_text(text: Any, color: Optional[str] = None, bg_color: Optional[str] = None) -> str:
        """
        Return ANSI-colored text with optional background.
        Supported colors (foreground):
            red, yellow, green, blue, white, magenta, cyan,
            lightred, lightyellow, lightgreen, lightblue,
            lightgray, darkgray, lightmagenta, lightcyan, default
        Supported background colors:
            black, red, green, yellow, blue, magenta, cyan, white, lightgray, darkgray, default
        """

        reset_code = "\033[0m"

        fg_colors = {
            "black": "\033[30m",
            "red": "\033[31m",
            "yellow": "\033[33m",
            "green": "\033[32m",
            "blue": "\033[34m",
            "white": "\033[97m",
            "magenta": "\033[35m",
            "cyan": "\033[36m",
            "lightred": "\033[91m",
            "lightyellow": "\033[93m",
            "lightgreen": "\033[92m",
            "lightblue": "\033[94m",
            "lightgray": "\033[37m",
            "darkgray": "\033[90m",
            "lightmagenta": "\033[95m",
            "lightcyan": "\033[96m",
            "default": "\033[39m"
        }

        bg_colors = {
            "black": "\033[40m",
            "red": "\033[41m",
            "green": "\033[42m",
            "yellow": "\033[43m",
            "blue": "\033[44m",
            "magenta": "\033[45m",
            "cyan": "\033[46m",
            "white": "\033[47m",
            "lightgray": "\033[100m",
            "darkgray": "\033[100m",  # unsure
            "default": "\033[49m"
        }

        fg_code = fg_colors.get(color, None) or ''
        bg_code = bg_colors.get(bg_color, None) or ''

        return f"{bg_code}{fg_code}{text}{reset_code}"

    @classmethod
    def progress_bar(cls, percent_done: float) -> str:
        """
        Update and print the progress bar with correct colors:
        - Processed segment
        - Processing segment
        - Unprocessed segment
        Percent is aligned at fixed position for stability.
        """
        BAR_WIDTH = 60
        PERCENT_POS = round(BAR_WIDTH / 2) - 3

        bar_fill = {
            'done': {'fg': 'lightyellow', 'fg_label': 'lightyellow', 'bg': 'blue', 'char': ' '},
            'in_progress': {'fg': 'black', 'fg_label': 'black', 'bg': 'yellow', 'char': '•'},
            'undone': {'fg': 'lightyellow', 'fg_label': 'cyan', 'bg': 'black', 'char': '•'},
        }
        # █ ░ ░

        bar_chars = []
        filled_len = int(BAR_WIDTH * percent_done / 100)

        # Fixed position for percent text (0-indexed)
        percent_str = "{0:{spec}}%".format(percent_done, spec=f"{bar_fill.get('undone').get('char')}>5.1f")
        # percent_str = f"{percent_done:bar_fill.get('undone').get('bg')5.1f}% "

        for i in range(BAR_WIDTH):
            # Determine segment color
            if filled_len == BAR_WIDTH:
                status = 'done'
            elif i < filled_len - 1:
                status = 'done'
            elif i == filled_len - 1:
                status = 'in_progress'
            else:
                status = 'undone'

            bg = bar_fill.get(status).get('bg')
            char = bar_fill.get(status).get('char')
            fg = bar_fill.get(status).get('fg')

            # Overlay percent text if it falls at this position
            idx_in_percent = i - PERCENT_POS
            if 0 <= idx_in_percent < len(percent_str):
                if bar_fill.get('undone').get('char') != percent_str[idx_in_percent]:
                    char = percent_str[idx_in_percent]
                    fg = bar_fill.get(status).get('fg_label')

            bar_chars.append(cls.colorize_text(char, color=fg, bg_color=bg))

        return f"{''.join(bar_chars)}"

