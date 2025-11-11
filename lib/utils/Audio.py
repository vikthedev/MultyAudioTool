import re
from typing import List, Union, Optional, Literal, overload


class Audio:
    """Utility class for audio channel layout transformations between DTS and Dolby formats."""

    @staticmethod
    def get_num_channels(value: Optional[Union[int, str]]) -> Optional[int]:
        """
        Parse a realistic channel layout string (e.g. "5.1", "7+1+4", "2/1").
        Returns the total number of channels, or 0 if format is invalid.
        """

        result = None

        value = str(value)

        if value and (
                match := re.match(r"([5-9]\+1\+[246]|[1-9]\+[01]|1[0-6]|[1-9])", value
                        .replace(".", "+")
                        .replace("/", "+")
                        .replace(",", "+"))):
            try:
                result = sum(map(int, match.group(1).split("+")))
            except ValueError:
                pass

        return result

    @staticmethod
    def normalize_layout_codes(value: Optional[Union[str, List[str]]], just_split: bool = False) -> List[str]:
        """Convert input string/list of channel codes into Dolby (DD) codes list."""

        # Normalize input to a single string
        value = " ".join(value) if isinstance(value, list) else value

        if not isinstance(value, str):
            value = ""
        else:
            value = value.replace(",", " ").replace("+", " ").strip()
            if not just_split:
                value = re.sub(r"L((?:[sbwct][rdfmr]?)?)R\1", r"L\1 R\1", value)
                value = re.sub(r"([TB][fsb])l\1r", r"\1l \1r", value)
            value = re.sub(r"\s+", " ", value)

        return value.split(" ") if value else []

    @classmethod
    def indexes_remix_dts_to_dolby(cls, value: Optional[Union[str, List[str]]],
                                   index_base: Literal[0, 1] = 0) -> Optional[List[int]]:
        return cls.remix_dts_to_dolby_layout(value=value, retval='index', index_base=index_base)

    @classmethod
    def names_remix_dts_to_dolby(cls, value: Optional[Union[str, List[str]]]) -> Optional[List[str]]:
        return cls.remix_dts_to_dolby_layout(value=value, retval='name')

    @classmethod
    @overload
    def remix_dts_to_dolby_layout(cls,
                                  value: Optional[Union[str, List[str]]],
                                  retval: Literal["index"],
                                  index_base: Literal[0, 1] = 0) -> Optional[List[int]]:
        ...

    @classmethod
    @overload
    def remix_dts_to_dolby_layout(cls,
                                  value: Optional[Union[str, List[str]]],
                                  retval: Literal["name"]) -> Optional[List[str]]:
        ...

    @classmethod
    def remix_dts_to_dolby_layout(cls,
                                  value: Optional[Union[str, List[str]]],
                                  retval: Literal['index', 'name'] = 'index',
                                  index_base: Literal[0, 1] = 0) -> Optional[List[Union[int, str]]]:
        """Return remixed layout that converts DTS channel order into Dolby ordering."""

        channels = cls.normalize_layout_codes(value, just_split=True)

        remix: Optional[List[int]] = None

        # Only true DTS layouts require remapping
        if cls.is_dts_order(channels):

            base = ["L", "R", "C", "LFE"]

            # Dolby front channels in canonical order
            remix = [
                ((channels.index(cname) + index_base) if retval == 'index' else cname)
                for cname in base
                if cname in channels
            ]

            # Add remaining channels in original DTS order
            if len(remix) < len(channels):
                remix.extend(
                    ((ci + index_base) if retval == 'index' else cname)
                    for ci, cname in enumerate(channels)
                    if cname not in base
                )

        return remix

    @staticmethod
    def is_dts_order(channels: list[str]) -> bool:
        """
        Return True if channels use DTS-style ordering:
        Center first, LFE last. Requires at least L,R,C.
        Mono/stereo or incomplete fronts cannot be DTS.
        """
        if not channels:
            return False

        # DTS always has full front trio
        required_fronts = {"L", "R", "C"}
        if not required_fronts.issubset(channels):
            return False

        # Check DTS front order: C, L, R (C must be first of them)
        fronts_in_track = [ch for ch in channels if ch in required_fronts]
        if fronts_in_track[0] != "C":
            return False

        # LFE must be last if present
        return not ("LFE" in channels and channels[-1] != "LFE")
