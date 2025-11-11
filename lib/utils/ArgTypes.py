from argparse import ArgumentTypeError
from pathlib import Path
from typing import Optional, List


class ArgTypes:
    @staticmethod
    def parse_optional_path(value: str) -> Optional[Path]:
        return Path(value).absolute() if value.strip() else None

    @staticmethod
    def parse_required_path(value: str) -> Path:
        if not value.strip():
            raise ArgumentTypeError("Input path cannot be empty")
        return Path(value).absolute()

    @classmethod
    def parse_existing_path(cls, value: str) -> Path:
        path = cls.parse_required_path(value)
        if not path.exists():
            raise ArgumentTypeError(f"Input file must exist, got '{value}'")
        return path

    @staticmethod
    def parse_delay(value: str) -> int:
        result: int
        try:
            if value.endswith('s'):
                result = round(float(value[:-1]) * 48000)  # 48000  Hz
            else:
                result = int(value)
        except ValueError:
            raise ArgumentTypeError(f"Invalid delay format: {value}")
        return result

    @staticmethod
    def parse_gain(value: Optional[str]) -> Optional[int]:
        result: Optional[int] = None
        val = value.strip().lower() if value else None
        if val:
            try:
                result = int(value)
            except ValueError:
                raise ArgumentTypeError(f"Invalid gain value: {value}")
        return result

    @staticmethod
    def parse_bool(value: str) -> bool:
        result: bool
        normalized = value.strip().lower()
        if normalized in ('yes', 'true', '1'):
            result = True
        elif normalized in ('no', 'false', '0'):
            result = False
        else:
            raise ArgumentTypeError(f"Boolean value expected, got '{value}'")
        return result

    @staticmethod
    def parse_channels_filter(value: str) -> List[str]:
        return stripped.split(",") if (stripped := value.strip(" ,")) else []
