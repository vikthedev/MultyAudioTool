import os
import re
import shutil
import sys
from typing import Optional, Any, Union, Literal

from lib.utils import Format


class Console:
    @staticmethod
    def prepare():
        """Prepare Windows console for UTF-8 and ANSI escape sequences safely."""
        if os.name == "nt":
            try:
                # UTF-8 for subsequent output
                os.system('chcp 65001 >NUL 2>NUL')
                # Enable ANSI escape codes
                os.system('')
            except (OSError, PermissionError, KeyboardInterrupt):
                pass  # ignore safely in restricted or interrupted environments

    @classmethod
    def colored_print(cls,
                      text: Any,
                      color: Optional[str] = None,
                      bg_color: Optional[str] = None,
                      fin: bool = True) -> None:
        """ Prints colored text to console """
        text = Format.to_tuple(text)
        text = tuple(Format.colorize_text(item, color=color, bg_color=bg_color)
                     for item in text)
        cls.tuple_print(text=text, sep=" ", fin=fin)

    @classmethod
    def tuple_print(cls,
                    text: Union[Any, tuple],
                    sep: str = " ",
                    fin: bool = True
                    ) -> None:
        """
        Unified print:
        - If text contains ANSI escape codes -> sys.stdout.write
        - Otherwise -> print()
        """
        text = sep.join(str(i) for i in Format.to_tuple(text))

        # Detect ANSI escape codes
        if "\033[" in text:
            cls.prepare()
            sys.stdout.write(text)
            if fin:
                sys.stdout.write("\n")
                sys.stdout.flush()
        else:
            print(text, end="\n" if fin else "")

    @classmethod
    def block_print(cls, text: Any, rows_up: int = 0, block_height: Optional[int] = None, fin: bool = False, clear_empty: bool = True):
        """
        Writes a block of console lines, optionally rewriting previous lines.
        """
        cls.prepare()

        lines: list = ("\n".join(str(i) for i in Format.to_tuple(text))).strip().splitlines()

        num_lines = len(lines)

        if block_height is None or block_height < 1:
            block_height = num_lines

        # Adapts to current terminal width
        width = shutil.get_terminal_size(fallback=(105, 24)).columns

        # Move cursor up to start of block
        if rows_up is not None:
            if rows_up > 0:
                sys.stdout.write('\033[F' * rows_up)

        for i in range(block_height):
            # Get existing line or empty if missing
            if i < num_lines:
                line = lines[i]
                strip_line = Format.strip_ansi(line)
            else:
                strip_line = line = ""

            # create extra right padding
            width_padding = (width - len(strip_line)) if line or clear_empty else 0

            if width_padding > 0:
                # print spaces to clear possible previous text
                forward_padding = "".ljust(width_padding)
                # move cursor back to the beginning
                # back_padding = '\033[D' * (width_padding - 1)
            else:
                forward_padding = back_padding = ""

            # sys.stdout.write(f"\r{line}{forward_padding}{back_padding}")
            # Print line with extra padding for clearing existing
            sys.stdout.write(f"\r{line}{forward_padding}")
            # Print line again to put cursor to the end of line
            sys.stdout.write(f"\r{line}")

            # Add line break if is not the last
            if i < block_height - 1:
                sys.stdout.write('\n')
            sys.stdout.flush()

        # Add trailing newline if requested (to finalize block)
        if fin:
            sys.stdout.write('\n')
            sys.stdout.flush()

    @classmethod
    def align_print(cls,
                    text: Any,
                    align: Literal['left', 'right', 'center', 'custom'] = 'left',
                    width: int = 105,
                    pad_sym: str = " ",
                    trunc_sym: str = "...", color: str = "default"
                    ):
        """Prints aligned text in the console (left, center, right, or custom tags)."""
        text = ''.join(str(i) for i in Format.to_tuple(text))

        # Validate alignment and width
        align = align if align in ('left', 'right', 'center', 'custom') else 'left'
        width = width if isinstance(width, int) and 20 < width < 105 else 105

        # Initialize text blocks
        blocks = {'l': text if align == 'left' else '',
                  'c': text if align == 'center' else '',
                  'r': text if align == 'right' else ''}

        # Extract custom tag content only if align is 'custom'
        if align == 'custom':
            for al in ('l', 'c', 'r'):
                if f"[{al}]" in text:
                    # Use walrus operator to get match
                    if match := re.search(fr'\[{al}](.*?)\[/{al}]', text, re.DOTALL):
                        # Remove any remaining tags inside
                        blocks[al] = re.sub(r'\[/?[lcr]]', '', match.group(1))

        # Build clear_text for length checking
        clear_text = ' '.join(
            blocks[al].rstrip() if al == 'l'
            else blocks[al].strip() if al == 'c'
            else blocks[al].lstrip()
            for al in ('l', 'c', 'r')
        )

        # Case: exact fit
        if len(clear_text) == width:
            print(clear_text)
            return

        # Case: text exceeds width
        if len(clear_text) > width:
            words = clear_text.split()
            if len(words) == 1:
                # Single word → truncate in the middle
                keep = (width - len(trunc_sym)) // 2
                line = f"{words[0][:keep]}{trunc_sym}{words[0][-keep:] if keep > 0 else ''}"
            else:
                # Multiple words → truncate at the end
                line = clear_text[:width - len(trunc_sym)] + trunc_sym
            print(line)
            return

        # Case: text fits → position blocks
        line = [pad_sym] * width

        # Place left block
        for i, c in enumerate(blocks['l']):
            line[i] = c
        # Place right block
        for i, c in enumerate(blocks['r']):
            line[width - len(blocks['r']) + i] = c
        # Place center block
        if blocks['c']:
            start_center = (width - len(blocks['c'])) // 2
            for i, c in enumerate(blocks['c']):
                line[start_center + i] = c

        # Print final line, pad right if no right block
        cls.colored_print("\r" + "".join(line).rjust(width, pad_sym).replace(' ', pad_sym), color=color)

    @classmethod
    def align_ansi_print(cls,
                         text: Any,
                         align: Literal['left', 'right', 'center', 'custom'] = 'left',
                         width: int = 105,
                         pad_sym: str = " ",
                         trunc_sym: str = "..."
                         ):
        """Prints aligned text in the console (left, center, right, or custom tags), preserving ANSI/control codes."""
        text = ''.join(str(i) for i in Format.to_tuple(text))
        align = align if align in ('left', 'right', 'center', 'custom') else 'left'
        width = width if isinstance(width, int) and 20 < width < 105 else 105

        # Initialize blocks
        blocks = {'l': text if align == 'left' else '',
                  'c': text if align == 'center' else '',
                  'r': text if align == 'right' else ''}

        # Extract custom tags
        if align == 'custom':
            _is_found = False
            for al in ('l', 'c', 'r'):
                if f"[{al}]" in text:
                    if match := re.search(fr'\[{al}](.*?)\[/{al}]', text, re.DOTALL):
                        blocks[al] = re.sub(r'\[/?[lcr]]', '', match.group(1))
                        _is_found = True
            if not _is_found:
                blocks['l'] = re.sub(r'\[/?[lcr]]', '', text)

        # Compute visible length ignoring ANSI/control codes
        ansi_re = re.compile(r'\033\[[0-9;]*[A-Za-z]')
        ctrl_re = re.compile(r'\r|\033\[F')

        def visible_len(s):
            return len(ansi_re.sub('', ctrl_re.sub('', s)))

        vis_l, vis_c, vis_r = visible_len(blocks['l']), visible_len(blocks['c']), visible_len(blocks['r'])
        total_vis = vis_l + vis_c + vis_r
        if vis_l and (vis_c or vis_r):
            total_vis += 2
        if vis_c and vis_r:
            total_vis += 2

        # Helper: truncate preserving ANSI
        def truncate_ansi(s, max_len):
            result = []
            visible_count = 0
            open_ansi = []
            pattern = re.compile(r'(\033\[[0-9;]*[A-Za-z]|\r|\033\[F|.)')
            for m in pattern.finditer(s):
                ch = m.group(0)
                if ansi_re.match(ch):
                    result.append(ch)
                    open_ansi.append(ch)
                elif ctrl_re.match(ch):
                    result.append(ch)
                else:
                    if visible_count < max_len:
                        result.append(ch)
                        visible_count += 1
                    else:
                        break
            result.append(trunc_sym)
            # Close open ANSI codes
            if open_ansi:
                result.append('\033[0m')
            return ''.join(result)

        # Truncate if too long
        if total_vis > width:
            combined = ' '.join([b for _, b in blocks.items()])
            line = truncate_ansi(combined, width - len(trunc_sym))
        else:
            # Compute exact positions
            start_center = (width - vis_c) // 2 if vis_c else 0
            pad_left_center = max(start_center - vis_l, 0)
            pad_right = max(width - (vis_l + pad_left_center + vis_c + vis_r), 0)
            line = f"{blocks['l']}{pad_sym * pad_left_center}{blocks['c']}{pad_sym * pad_right}{blocks['r']}"

        # Single print
        cls.tuple_print(line)

    @classmethod
    def line_print(cls, style: str = "thin", color: str = "default", width: int = 105) -> None:
        """
        Prints a horizontal line in the console.
        """
        symbol = "═" if style == "double" else "━" if style == "thick" else "─" if style == "thin" else style
        width = width if isinstance(width, int) and 2 < width < 105 else 105
        cls.colored_print(symbol * width, color=color)

    @staticmethod
    def wait_press(prompt: str = "Press any key to continue...") -> None:
        """
        Cross-platform pause until user presses any key.
        Works both on Windows and Unix-like systems, safely falls back to input().
        """
        print()
        try:
            if os.name == 'nt':
                os.system("pause")
            else:
                # Works in most Linux/macOS shells
                os.system(f"/bin/bash -c 'read -s -n 1 -p \"{prompt}\"'")
                print()
        except (OSError, PermissionError, KeyboardInterrupt):
            # Fallback for restricted environments (IDEs, CI/CD)
            input(f"{prompt}\n")

    @staticmethod
    def cls():
        """ Clear console screen in a cross-platform way. """
        os.system('cls' if os.name == 'nt' else 'clear')
