from dataclasses import fields, is_dataclass
from typing import Optional, Dict, Any


class UpdatableMixin:
    """Provides recursive safe update() for dataclasses."""

    def update(self, params: Optional[Dict[str, Any]] = None):
        """Recursively update dataclass fields and properties."""
        if not params:
            return

        # collect all property names
        properties = {
            name for name, attr in vars(type(self)).items()
            if isinstance(attr, property)
        }

        # noinspection PyDataclass
        # collect public dataclass fields (ignore _private)
        public_fields = {
            f.name for f in fields(self)  # type: ignore[arg-type]
            if not f.name.startswith("_")
        }

        allowed = properties | public_fields

        for name, value in params.items():
            if name not in allowed:
                continue

            current_value = getattr(self, name, None)

            # recursive update if field is another dataclass with .update()
            if (
                    is_dataclass(current_value)
                    and isinstance(current_value, UpdatableMixin)
                    and isinstance(value, dict)
            ):
                current_value.update(value)
            else:
                setattr(self, name, value)
