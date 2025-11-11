__all__ = ["ALIAS", "EXT_SUFFIX", "PARSER", "CONVERTER",
           "PATH", "CLASS_NAME",
           "REQUIRED", "ENABLED", "DISABLED", "SELECTABLE",
           "FALSE", "TRUE", "NO", "YES"
           ]

from enum import StrEnum, auto


class StrConstants(StrEnum):
    ALIAS = auto()
    EXT_SUFFIX = auto()
    PARSER = auto()
    CONVERTER = auto()
    PATH = auto()
    CLASS_NAME = auto()
    REQUIRED = auto()
    ENABLED = auto()
    DISABLED = auto()
    SELECTABLE = auto()


ALIAS, EXT_SUFFIX, PARSER, CONVERTER = StrConstants.ALIAS, StrConstants.EXT_SUFFIX, StrConstants.PARSER, StrConstants.CONVERTER
PATH, CLASS_NAME = StrConstants.PATH, StrConstants.CLASS_NAME
REQUIRED, ENABLED, DISABLED, SELECTABLE = StrConstants.REQUIRED, StrConstants.ENABLED, StrConstants.DISABLED, StrConstants.SELECTABLE
FALSE = NO = False
TRUE = YES = True
