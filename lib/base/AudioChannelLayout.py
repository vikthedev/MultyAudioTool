from enum import Enum
from typing import List, Optional, Dict, Self, Union

from lib.Constants import SELECTABLE
from lib.utils import Audio


class AudioChannelLayout(Enum):
    """Mapping of FFmpeg standard layouts to ordered list of Dolby channel codes (DD)."""

    MONO = {
        "DD": "C",
        "FF": "FC",
        "BD": "C",
        SELECTABLE: True
    }
    STEREO = {
        "DD": "L R",
        "FF": "FL FR",
        "BD": "L R",
        SELECTABLE: True
    }
    L_2_1 = {
        "DD": "L R LFE",
        "FF": "FL FR LFE",
        "BD": "L R LFE"
    }
    L_3_0 = {
        "DD": "L R C",
        "FF": "FL FR FC",
        "BD": "C L R",
        SELECTABLE: True
    }
    L_3_0_BACK = {
        "DD": "L R Bc",
        "FF": "FL FR BC",
        "BD": "L R Cb"
    }
    L_4_0 = {
        "DD": "L R C Bc",
        "FF": "FL FR FC BC",
        "BD": "C L R Cb",
        SELECTABLE: True
    }
    QUAD = {
        "DD": "L R Lrs Rrs",
        "FF": "FL FR BL BR",
        "BD": "L R Lb Rb"
    }
    QUAD_SIDE = {
        "DD": "L R Ls Rs",
        "FF": "FL FR SL SR",
        "BD": "L R Ls Rs"
    }
    L_3_1 = {
        "DD": "L R C LFE",
        "FF": "FL FR FC LFE",
        "BD": "C L R LFE",
        SELECTABLE: True
    }
    L_5_0 = {
        "DD": "L R C Lrs Rrs",
        "FF": "FL FR FC BL BR",
        "BD": "C L R Lb Rb"
    }
    L_5_0_SIDE = {
        "DD": "L R C Ls Rs",
        "FF": "FL FR FC SL SR",
        "BD": "C L R Ls Rs",
        SELECTABLE: True
    }
    L_4_1 = {
        "DD": "L R C LFE Bc",
        "FF": "FL FR FC LFE BC",
        "BD": "C L R Cb LFE"
    }
    L_5_1 = {
        "DD": "L R C LFE Lrs Rrs",
        "FF": "FL FR FC LFE BL BR",
        "BD": "C L R Lb Rb LFE"
    }
    L_5_1_SIDE = {
        "DD": "L R C LFE Ls Rs",
        "FF": "FL FR FC LFE SL SR",
        "BD": "C L R Ls Rs LFE",
        SELECTABLE: True
    }
    L_6_0 = {
        "DD": "L R C Bc Ls Rs",
        "FF": "FL FR FC BC SL SR",
        "BD": "C L R Cb Ls Rs"
    }
    L_6_0_FRONT = {
        "DD": "L R Lc Rc Ls Rs",
        "FF": "FL FR FLC FRC SL SR",
        "BD": "L R Lc Rc Ls Rs"
    }
    HEXAGONAL = {
        "DD": "L R C Lrs Rrs Bc",
        "FF": "FL FR FC BL BR BC",
        "BD": "C L R Lb Rb Cb"
    }
    L_6_1 = {
        "DD": "L R C LFE Bc Ls Rs",
        "FF": "FL FR FC LFE BC SL SR",
        "BD": "C L R Cb Ls Rs LFE"
    }
    L_6_1_BACK = {
        "DD": "L R C LFE Lrs Rrs Bc",
        "FF": "FL FR FC LFE BL BR BC",
        "BD": "C L R Lb Rb Cb LFE"
    }
    L_6_1_FRONT = {
        "DD": "L R LFE Lc Rc Ls Rs",
        "FF": "FL FR LFE FLC FRC SL SR",
        "BD": "L R Lc Rc Ls Rs LFE"
    }
    L_7_0 = {
        "DD": "L R C Lrs Rrs Ls Rs",
        "FF": "FL FR FC BL BR SL SR",
        "BD": "C L R Lb Rb Ls Rs"
    }
    L_7_0_FRONT = {
        "DD": "L R C Lc Rc Ls Rs",
        "FF": "FL FR FC FLC FRC SL SR",
        "BD": "C L R Lc Rc Ls Rs"
    }
    L_7_1 = {
        "DD": "L R C LFE Ls Rs Lrs Rrs",
        "FF": "FL FR FC LFE BL BR SL SR",
        "BD": "C L R Lb Rb Ls Rs LFE",
        "TH": "L R C LFE Ls Rs Lb Rb",
        SELECTABLE: True
    }
    L_7_1_WIDE = {
        "DD": "L R C LFE Lrs Rrs Lc Rc",
        "FF": "FL FR FC LFE BL BR FLC FRC",
        "BD": "C L R Lb Rb Lc Rc LFE"
    }
    L_7_1_WIDE_SIDE = {
        "DD": "L R C LFE Lc Rc Ls Rs",
        "FF": "FL FR FC LFE FLC FRC SL SR",
        "BD": "C L R Lc Rc Ls Rs LFE"
    }
    L_7_1_TOP = {
        "DD": "L R C LFE Lrs Rrs Tfl Tfr",
        "FF": "FL FR FC LFE BL BR TFL TFR",
        "BD": "C L R Lb Rb Tfl Tfr LFE"
    }
    OCTAGONAL = {
        "DD": "L R C Lrs Rrs Bc Ls Rs",
        "FF": "FL FR FC BL BR BC SL SR",
        "BD": "C L R Lb Rb Cb Ls Rs"
    }
    CUBE = {
        "DD": "L R Lrs Rrs Tfl Tfr Tbl Tbr",
        "FF": "FL FR BL BR TFL TFR TBL TBR",
        "BD": "L R Lb Rb Tfl Tfr Tbl Tbr"
    }
    HEXADECAGONAL = {
        "DD": "L R C Lrs Rrs Bc Ls Rs Tfl Tfc Tfr Tbl Tbc Tbr Lw Rw",
        "FF": "FL FR FC BL BR BC SL SR TFL TFC TFR TBL TBC TBR WL WR",
        "BD": "C L R Lb Rb Cb Ls Rs Tfl Tfc Tfr Tbl Tbc Tbr Lw Rw"
    }
    ATMOS = {
        "DD": "L R C LFE Ls Rs Lrs Rrs Lw Rw Ltf Rtf Ltm Rtm Ltr Rtr",
        "FF": "FL FR FC LFE SL SR BL BR WL WR Ltf Rtf Ltm Rtm Ltr Rtr",
        "BD": "C L R Ls Rs Lb Rb Lw Rw Ltf Rtf Ltm Rtm Ltr Rtr LFE",
        SELECTABLE: True
    }

    def __init__(self, value: Dict[str, str]):
        """Initialize channel alias for quick lookup."""
        self.selectable = value.get(SELECTABLE, False)
        self.alias = (self.name
                      .replace("L_", "")
                      .replace("_WIDE_SIDE", "(wide-side)")
                      .replace("_WIDE", "(wide)")
                      .replace("_SIDE", "(side)")
                      .replace("_BACK", "(back)")
                      .replace("_FRONT", "(front)")
                      .replace("_TOP", "(top)")
                      .replace("_", ".")
                      .lower()
                      )
        self._dd_layout = value.get("DD", "").strip()
        self._ff_layout = value.get("FF", "").strip()
        self._bd_layout = value.get("BD", "").strip()
        self._th_layout = value.get("TH", "").strip() or self._dd_layout


    @property
    def dolby_layout(self) -> str:
        """Return layout as a string row of Dolby codes."""
        return self._dd_layout

    @property
    def dolby_channels(self) -> List[str]:
        """Return layout as list of Dolby codes."""
        return self._dd_layout.split(" ")

    @property
    def truehd_layout(self) -> str:
        """Return TrueHD layout as a string row of Dolby codes."""
        return self._th_layout

    @property
    def truehd_channels(self) -> List[str]:
        """Return TrueHD layout as list of Dolby codes."""
        return self._th_layout.split(" ")

    @property
    def ffmpeg_layout(self) -> str:
        """Return layout as a string row of ffmpeg codes."""
        return self._ff_layout

    @property
    def ffmpeg_channels(self) -> List[str]:
        """Return layout as list of ffmpeg codes."""
        return self._ff_layout.split(" ")

    @property
    def bluray_layout(self) -> str:
        """Return layout as a string row of ffmpeg codes."""
        return self._bd_layout

    @property
    def bluray_channels(self) -> List[str]:
        """Return layout as list of ffmpeg codes."""
        return self._bd_layout.split(" ")

    @classmethod
    def get(cls, value: Optional[str]) -> Optional[Self]:
        """Return AudioChannelLayout instance by any known alias."""
        return cls.get_by_alias(value) or cls.get_by_layout(value)

    @classmethod
    def get_by_alias(cls, value: Optional[str]) -> Optional[Self]:
        """Return AudioChannelLayout instance by any known alias."""
        if not value:
            return None
        match value:
            case '1.0':
                value = 'mono'
            case '2.0':
                value = 'stereo'
            case '9.1.6':
                value = 'atmos'
            case _:
                value = value.lower().strip().replace(" (", "(")
        return next((member for member in cls if value == member.alias), None)

    @classmethod
    def get_by_layout(cls, value: Optional[Union[str, list]]) -> Optional[Self]:
        """Return AudioChannelLayout instance by ffmpeg or dolby layout string."""
        value = " ".join(Audio.normalize_layout_codes(value)).lower()
        return (
            next((member for member in cls if value in
                  [member.dolby_layout.lower(), member.truehd_layout.lower(),
                   member.ffmpeg_layout.lower(), member.bluray_layout.lower()]), None)) \
            if value else None

    @classmethod
    def get_selectable_list(cls) -> list:
        return [member.alias for member in cls if member.selectable] or []
