import re
from enum import Enum
from typing import Dict, Optional, Self, Union, Literal, List

from lib.utils import Audio


class AudioChannelName(Enum):
    """Unified channel name mapping between Dolby, FFmpeg, and Blu-ray naming systems."""

    # --- Base Channels ---
    L = {"DD": "L", "FF": "FL", "BD": "L", "ALIAS": "Front Left"}
    R = {"DD": "R", "FF": "FR", "BD": "R", "ALIAS": "Front Right"}
    C = {"DD": "C", "FF": "FC", "BD": "C", "ALIAS": "Center"}
    LFE = {"DD": "LFE", "FF": "LFE", "BD": "LFE", "ALIAS": "Low Frequency Effects"}
    LFE2 = {"DD": "LFE2", "FF": "LFE2", "BD": "LFE2", "ALIAS": "Low Frequency 2"}
    BC = {"DD": "Bc", "FF": "BC", "BD": "Cb", "ALIAS": "Back Center"}

    # --- Surround / Rear ---
    Ls = {"DD": "Ls", "FF": "SL", "BD": "Ls", "ALIAS": "Surround Left"}
    Rs = {"DD": "Rs", "FF": "SR", "BD": "Rs", "ALIAS": "Surround Right"}
    Lrs = {"DD": "Lrs", "FF": "BL", "BD": "Lb", "ALIAS": "Left Rear Surround"}
    Rrs = {"DD": "Rrs", "FF": "BR", "BD": "Rb", "ALIAS": "Right Rear Surround"}

    # --- Surround Direct (Dolby-specific) ---
    Lsd = {"DD": "Lsd", "FF": "SDL", "BD": "Lsd", "ALIAS": "Surround Direct Left"}
    Rsd = {"DD": "Rsd", "FF": "SDR", "BD": "Rsd", "ALIAS": "Surround Direct Right"}

    # --- Wide Channels ---
    Lw = {"DD": "Lw", "FF": "WL", "BD": "Lw", "ALIAS": "Wide Left"}
    Rw = {"DD": "Rw", "FF": "WR", "BD": "Rw", "ALIAS": "Wide Right"}

    # --- Front Extended ---
    Lc = {"DD": "Lc", "FF": "FLC", "BD": "Lc", "ALIAS": "Front Left of Center"}
    Rc = {"DD": "Rc", "FF": "FRC", "BD": "Rc", "ALIAS": "Front Right of Center"}

    # --- Top / Height Channels ---
    Tc = {"DD": "Tc", "FF": "TC", "BD": "Tc", "ALIAS": "Top Center"}
    Tfl = {"DD": "Tfl", "FF": "TFL", "BD": "Tfl", "ALIAS": "Top Front Left"}
    Tfc = {"DD": "Tfc", "FF": "TFC", "BD": "Tfc", "ALIAS": "Top Front Center"}
    Tfr = {"DD": "Tfr", "FF": "TFR", "BD": "Tfr", "ALIAS": "Top Front Right"}
    Tbl = {"DD": "Tbl", "FF": "TBL", "BD": "Tbl", "ALIAS": "Top Back Left"}
    Tbc = {"DD": "Tbc", "FF": "TBC", "BD": "Tbc", "ALIAS": "Top Back Center"}
    Tbr = {"DD": "Tbr", "FF": "TBR", "BD": "Tbr", "ALIAS": "Top Back Right"}
    Tsl = {"DD": "Tsl", "FF": "TSL", "BD": "Tsl", "ALIAS": "Top Side Left"}
    Tsr = {"DD": "Tsr", "FF": "TSR", "BD": "Tsr", "ALIAS": "Top Side Right"}

    # --- Bottom Channels ---
    Bfc = {"DD": "Bfc", "FF": "BFC", "BD": "Bfc", "ALIAS": "Bottom Front Center"}
    Bfl = {"DD": "Bfl", "FF": "BFL", "BD": "Bfl", "ALIAS": "Bottom Front Left"}
    Bfr = {"DD": "Bfr", "FF": "BFR", "BD": "Bfr", "ALIAS": "Bottom Front Right"}

    # --- Atmos-specific Channels ---
    Ltf = {"DD": "Ltf", "FF": None, "BD": "Ltf", "ALIAS": "Left Top Front"}
    Rtf = {"DD": "Rtf", "FF": None, "BD": "Rtf", "ALIAS": "Right Top Front"}
    Ltm = {"DD": "Ltm", "FF": None, "BD": "Ltm", "ALIAS": "Left Top Middle"}
    Rtm = {"DD": "Rtm", "FF": None, "BD": "Rtm", "ALIAS": "Right Top Middle"}
    Ltr = {"DD": "Ltr", "FF": None, "BD": "Ltr", "ALIAS": "Left Top Rear"}
    Rtr = {"DD": "Rtr", "FF": None, "BD": "Rtr", "ALIAS": "Right Top Rear"}

    # --- Utility methods ---
    def __init__(self, value: Dict[str, Optional[str]]):
        """Initialize channel aliases for quick lookup."""
        self._aliases = {v.lower() for k, v in value.items() if v and k != "ALIAS"}

    @property
    def dd_code(self) -> str:
        """Return Dolby/Atmos channel code."""
        return self.value["DD"]

    @property
    def ff_code(self) -> Optional[str]:
        """Return FFmpeg channel code or fallback to DD code."""
        return self.value["FF"] or self.dd_code

    @property
    def bd_code(self) -> Optional[str]:
        """Return Blu-ray/TrueHD/DTS channel code or fallback to DD code."""
        return self.value["BD"] or self.dd_code

    @property
    def alias(self) -> str:
        """Return human-readable alias."""
        return self.value["ALIAS"]

    @classmethod
    def get_code(cls, value: Optional[str]) -> Optional[Self]:
        """Return AudioChannelName instance by any known alias."""
        if not value:
            return None
        val = value.lower()
        return next((member for member in cls if val in member._aliases), None)

    @classmethod
    def convert_codes(cls, value: Optional[Union[str, List[str]]],
                      direction: Literal["DD", "FF", "BD"] = "DD") -> List[str]:
        """Convert input channel codes to Dolby (DD), FFmpeg (FF), or BD format."""
        value = Audio.normalize_layout_codes(value)
        if not value:
            return []

        code_attr = {
            "DD": "dd_code",
            "FF": "ff_code",
            "BD": "bd_code",
        }.get(direction, "dd_code")

        return [
            getattr(c, code_attr) if (c := cls.get_code(v)) else v
            for v in value
        ]
