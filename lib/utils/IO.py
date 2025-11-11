import configparser
import ctypes
import os
import re
import shutil
import sys
import time
from pathlib import Path
from subprocess import run, CalledProcessError, DEVNULL, SubprocessError
from typing import Optional, List, Any, Union, Dict

from lib.utils import Format


class IO:
    @staticmethod
    def put_params_to_file(file: Path, params: Optional[Dict[str, Any]] = None, **kwargs) -> None:
        """
        Save key=value pairs into a text file.
        - Accepts a dict via 'params' or arbitrary key=value pairs via kwargs.
        - Each pair is written on a separate line.
        - Ignores reserved keys: 'file', 'params'.
        """

        # ---- Centralized normalization ----
        normalized: Dict[str, Any] = {}

        if params and isinstance(params, dict):
            normalized.update(params)
        else:
            normalized.update(kwargs)
            if 'kwargs' in normalized and isinstance(normalized['kwargs'], dict):
                nested = normalized.pop('kwargs')
                normalized.update(nested)

        # ---- Filtering and serialization ----
        lines: List[str] = []
        for key, value in normalized.items():
            clean_key = Format.to_str(key, strip=True)
            if clean_key and clean_key not in {"cls", "file", "params"}:
                lines.append(f"{clean_key}={value if value is not None else ''}")

        # ---- Write to file ----
        result: str = "\n".join(lines)
        if result:
            try:
                with file.open("w", encoding="utf-8") as f:
                    f.write(result + "\n")
            except (FileNotFoundError, OSError):
                pass

    @staticmethod
    def get_params_from_file(file: Path, names: Optional[List[str]] = None) -> Optional[Dict[str, str]]:
        """
        Load key=value pairs from a file and optionally filter by names.
        Key names are stripped and validated; values are kept as-is.
        Returns None if file missing or contains no valid data.
        """
        result: Optional[Dict[str, str]] = None

        if file.exists():
            try:
                with file.open("r", encoding="utf-8") as f:
                    data = {}
                    for line in f:
                        if "=" in line:
                            key, val = line.strip().split("=", 1)
                            clean_key = Format.to_str(key, strip=True)
                            if clean_key:
                                data[clean_key] = val
            except (FileNotFoundError, OSError):
                data = {}

            if names:
                normalized_names = [n for n in (Format.to_str(name, strip=True) for name in names) if n]
                result = {n: data.get(n) for n in normalized_names}
            elif data:
                result = data

        return result

    @classmethod
    def read_ini(cls,
                 file: Union[str, Path],
                 section: Optional[str] = None,
                 flat: bool = False
                 ) -> Optional[Dict[str, dict]]:
        """
        Read INI or key=value file safely, detect format from first bytes.
        Returns None if file missing or contains no valid data.
        """

        def validate_ini(fl: Path, sec: Optional[str] = None) -> Optional[bool]:
            """Fix incorrect ini file (without Section Name)"""
            if not fl.exists() or os.path.getsize(fl) < 1:
                return False
            has_section = has_kv_pair = False
            # Read small header chunk to detect structure
            with open(fl, "rb") as f:
                header = Format.to_str(f.read(256).decode("utf-8", errors="ignore"), strip=True)
                if match := re.search(r"^(?P<has_section>\[[^\]]+\])?(?P<has_kv_pair>[a-z0-9_\-\.]+\s*=)?",
                                      header, flags=re.IGNORECASE):
                    has_section = bool(match.group("has_section"))
                    has_kv_pair = bool(match.group("has_kv_pair"))

            if has_kv_pair and not has_section:
                content = file.read_text(encoding="utf-8")
                file.write_text(f"[{sec or 'DEFAULT'}]\n{content}", encoding="utf-8")
                has_section = True

            return has_section and has_kv_pair

        file = Path(file)

        if not validate_ini(file, section):
            return None

        # ---- Read with ConfigParser ----
        cfg = configparser.ConfigParser()
        cfg.optionxform = str  # preserve key case
        cfg.read(file, encoding="utf-8")

        if section is not None and section not in cfg:
            section = ''  # mark as non-existent

        if section is not None:  # Single section Flat
            result = (
                {k: (val if (val := v.strip()) else None)
                 for k, v in cfg[section].items()}
                if section in cfg else None)
        elif flat:  # All sections Flat
            result = {
                k: (v.strip() or None)
                for sn, si in cfg.items()
                for k, v in si.items()
            }
        else:  # All sections Nested
            result = {
                sn: {k: (val if (val := v.strip()) else None)
                     for k, v in si.items()}
                for sn, si in cfg.items()
                if si.items()
            }

        return result

    @classmethod
    def write_ini(
            cls,
            file: Union[str, Path],
            section: Optional[str] = None,
            params: Optional[Dict[str, Any]] = None,
            **kwargs
    ) -> None:
        """Update or create INI file; supports flat, nested, and mixed updates."""
        file = Path(file)

        # ---- Merge inputs ----
        data = {}
        if isinstance(section, dict) and not params:
            data.update(section)
            section = None
        elif params:
            data.update(params)
        if kwargs:
            data.update(kwargs)
        if not data:
            return

        # ---- Read existing INI ----
        existing = cls.read_ini(file) or {}
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict({
            sn: {k: "" if v is None else str(v) for k, v in si.items()}
            for sn, si in existing.items()
        })

        # ---- Helper to update a section ----
        def apply_to_section(sec_name: str, pairs: Dict[str, Any]) -> None:
            if sec_name not in cfg:
                cfg.add_section(sec_name)
            for k, v in pairs.items():
                cfg[sec_name][k] = "" if v is None else str(v)

        # ---- Unified iteration preserving input order ----
        for key, value in data.items():
            # --- Nested section dict ---
            if isinstance(value, dict):
                apply_to_section(key, value)
                continue

            # --- Flat pair ---
            val = "" if value is None else str(value)
            if section:
                apply_to_section(section, {key: val})
                continue

            # --- Auto-update across existing sections ---
            updated = False
            for sn in cfg.sections():
                if key in cfg[sn]:
                    cfg[sn][key] = val
                    updated = True
                    break
            if not updated:
                cfg["DEFAULT"][key] = val

        # ---- Write file ----
        try:
            with file.open("w", encoding="utf-8") as f:
                cfg.write(f)
        except (OSError, FileNotFoundError):
            pass

    @staticmethod
    def delete_files(files: Optional[Union[Path, List[Path]]]):
        """Delete  files in a Windows-safe way, fallback to unlink if needed."""
        if isinstance(files, Path):
            files = [files]
        for file_path in files:
            if file_path.exists():
                try:
                    run(
                        ['cmd', '/c', 'del', '/f', '/q', str(file_path)],
                        check=True,
                        shell=False
                    )
                except CalledProcessError:
                    try:
                        file_path.unlink()
                    except OSError as e:
                        print(f"Warning: failed to delete {file_path}: {e}")

    @staticmethod
    def is_executable_exists(bin_file: Union[str, Path]) -> bool:
        """
        Check whether the specified binary exists or is callable.
        Works for both absolute paths and binaries available via system PATH.
        Ensures the binary physically exists even if PATH entry is stale.
        """
        exists = False
        try:
            path = Path(bin_file)

            # Case 1: absolute or relative path to file
            if path.is_file():
                exists = True

            # Case 2: command found in PATH (and file exists)
            elif resolved := shutil.which(str(bin_file)):
                exists = Path(resolved).is_file()

            # Case 3: final check — try executing it directly
            if not exists:
                process = run(
                    [str(bin_file), '--version'],
                    stdout=DEVNULL,
                    stderr=DEVNULL,
                    check=False
                )
                exists = process.returncode == 0
        except (FileNotFoundError, OSError, SubprocessError, KeyboardInterrupt):
            exists = False

        return exists

    @classmethod
    def is_file_locked(cls, file_path: str, mode: str = "delete") -> Optional[bool]:
        """
        Check if a file is locked on Windows for 'write' or 'delete'.
        Returns: True if locked, False if not, None if file does not exist.
        """
        path = Path(file_path)
        mode = mode if mode in ("write", "delete") else "delete"
        locked: Optional[bool] = None

        if not path.exists():
            return None

        try:
            if mode == "write":
                # Try to open for writing (no creation, just access test)
                with path.open("a+b"):
                    pass
            else:
                # Test rename/restore for delete lock
                tmp_path = path.with_name(f"{path.name}.tmp_lock_check")
                path.rename(tmp_path)
                tmp_path.rename(path)
            locked = False
        except (OSError, PermissionError):
            pass

        return locked

    @classmethod
    def is_file_locked_low(cls, file_path: str, mode: str = "delete") -> Optional[bool]:
        """
        Check with WindowsAPI if a file is locked on Windows for 'write' or 'delete'
        Returns: True if locked, False if not, None if file does not exist.
        """
        path = Path(file_path)
        mode = mode if mode in ("write", "delete") else "delete"

        if not path.exists():
            return None

        GENERIC_WRITE = 0x40000000
        DELETE = 0x00010000
        FILE_SHARE_READ = 0x00000001
        FILE_SHARE_WRITE = 0x00000002
        FILE_SHARE_DELETE = 0x00000004
        OPEN_EXISTING = 3

        access = GENERIC_WRITE if mode == "write" else DELETE
        share_mode = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE
        handle = ctypes.windll.kernel32.CreateFileW(
            str(path),
            access,
            share_mode,
            None,
            OPEN_EXISTING,
            0,
            None
        )

        if handle == -1 or handle == ctypes.c_void_p(-1).value:
            locked = True
        else:
            ctypes.windll.kernel32.CloseHandle(handle)
            locked = False

        return locked

    @classmethod
    def is_file_locked_totally(cls,
                               file_path: str,
                               mode: str = "delete",
                               retries: int = 5,
                               delay: float = 0.4
                               ) -> Optional[bool]:
        """
        Check if a file remains locked on Windows for 'write' or 'delete'
        after several retries with delays.
        Returns: True if locked, False if not, None if file does not exist.
        """
        locked: Optional[bool] = None
        mode = mode if mode in ("write", "delete") else "delete"

        for _ in range(max(1, retries)):
            locked = cls.is_file_locked(file_path=file_path, mode=mode)
            if locked is not True:
                break
            time.sleep(delay)

        return locked

    @staticmethod
    def absolute_path(source: Union[str, Path],
                      allow_system_path: bool = False,
                      root_path: Optional[Union[str, Path]] = None
                      ) -> Path:
        """
        Return an absolute path for `file`, resolving relative paths
        against the given one or the script's root directory.
        If `allow_system_path` is True, simple filenames (like 'file.txt')
        may be returned without prepending the root directory.
        """
        source = source or Path('')
        root_path: Path = Path(root_path or Path(sys.argv[0]).parent)

        if isinstance(source, str):
            _source_path = Path(source.strip())
            condition = (
                    not _source_path.is_absolute()
                    and (not allow_system_path or (source != str(_source_path) or str(_source_path.parent) != '.'))
            )
            source = (root_path / _source_path).resolve() if condition else _source_path
        elif not source.is_absolute():
            source = (root_path / source).resolve()
        return source
