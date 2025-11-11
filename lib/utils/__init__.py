import importlib
import sys
from typing import Any, Optional

from .Format import Format
from .Console import Console
from .IO import IO
from .Proc import Proc
from .ArgTypes import ArgTypes
from .Audio import Audio

# quick print assignments
ctext = Format.colorize_text
cprint = Console.colored_print
tprint = Console.tuple_print
bprint = Console.block_print
line_print = Console.line_print


def center_print(text: Any, color: str = "default") -> None:
    Console.align_print(text=text, align='center', color=color)


def left_print(text: Any, color: str = "default") -> None:
    Console.align_print(text=text, align='left', color=color)


def right_print(text: Any, color: str = "default") -> None:
    Console.align_print(text=text, align='right', color=color)


def error_print(text: Any, code: Optional[int] = None) -> None:
    Console.colored_print(text=text, color=("red" if code else "white"))
    if code is not None:
        sys.exit(code)


__all__ = [
    "Format",
    "IO",
    "Console",
    "Proc",
    "Audio",
    "ArgTypes",
    "ctext", "cprint", "tprint", "bprint", "error_print",
    "line_print", "center_print", "left_print", "right_print"
]


# ----------------- uncategorized methods -----------------
def load_class(full_class_path: str, *args, **kwargs):
    """
    Dynamically imports a class by its full path and returns an instance of it or None.
    """
    try:
        module_name, class_name = full_class_path.rsplit('.', 1)
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)
        return cls(*args, **kwargs)
    except (ModuleNotFoundError, AttributeError, TypeError, ValueError):
        return None


def create_instance_by_name(class_name: str, namespace=None, *args, **kwargs):
    """
    Creates an instance of an already imported class by its name.
    Looks in the given namespace or in globals() by default.
    """
    namespace = namespace or globals()
    cls = namespace.get(class_name)
    return cls(*args, **kwargs) if isinstance(cls, type) else None
