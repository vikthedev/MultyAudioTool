import sys
from subprocess import Popen, PIPE, STDOUT, TimeoutExpired
from typing import Optional, List, Any, Union

from lib.utils import Console


class Proc:
    @staticmethod
    def run_cmd(
            cmd: List[Any],
            stdin: Optional[Union[Popen, Any]] = None,
            binary_out: bool = False,
            merge_stderr: bool = True,
            capture_stdout: Optional[bool] = None,
            close_stdin: bool = False
    ) -> Popen:
        """
        Run a subprocess command with flexible stdin/stdout/stderr handling.

        - Automatically prevents merging stderr into stdout if stdin is a pipe
          (to avoid corrupting a byte stream).
        - Automatically sets stdout=PIPE if merge_stderr=True for text streams.
        - Optionally closes the provided stdin pipe to signal EOF to the child process.

        Args:
            cmd: List of command arguments (strings or convertible to strings)
            stdin: Popen instance to use as input pipe, or smth else for PIPE
            binary_out: True for byte streams, False for text streams (line-buffered)
            merge_stderr: If True, stderr is merged into stdout (only if stdout is PIPE)
            capture_stdout:
                True  -> stdout PIPE
                False -> stdout not captured (goes to parent)
                None  -> auto: stdout PIPE if merge_stderr=True, else None
            close_stdin: If True and stdin is a Popen, closes its stdout immediately

        Returns:
            Popen object
        """

        # Convert all command parts to strings, ignore None
        cmd = [str(v) for v in cmd if v is not None]

        # Determine stdin
        stdin_pipe = stdin.stdout if isinstance(stdin, Popen) else PIPE

        # Disable merge_stderr if we have a byte pipe as stdin
        if merge_stderr and binary_out:
            merge_stderr = False

        # Determine stdout
        if capture_stdout is None:
            # Auto: if merge_stderr=True for text, stdout must be PIPE to merge safely
            stdout_pipe = PIPE if (merge_stderr and not binary_out) else None
        else:
            stdout_pipe = PIPE if capture_stdout else None

        # Determine stderr
        stderr_pipe = STDOUT if merge_stderr and stdout_pipe else PIPE

        # Build Popen kwargs
        popen_kwargs = {
            "stdin": stdin_pipe,
            "stdout": stdout_pipe,
            "stderr": stderr_pipe,
            "shell": False
        }

        if binary_out:
            popen_kwargs["bufsize"] = 0
        else:
            popen_kwargs["bufsize"] = 1
            popen_kwargs["universal_newlines"] = True

        # Launch the process
        proc = Popen(cmd, **popen_kwargs)
        # Optionally close the parent's copy of stdin to signal EOF
        if close_stdin and isinstance(stdin, Popen):
            stdin.stdout.close()

        return proc

    @classmethod
    def handle_interrupt(cls, *procs: Optional[Popen], process_name: str) -> int:
        """Processing KeyboardInterrupt exception."""
        cls.terminate_process(*procs)
        Console.colored_print(f'\n\n{process_name} interrupted.', 'red')
        return 1

    @staticmethod
    def terminate_process(*procs: Optional[Popen]) -> None:
        """Terminate subprocesses."""
        for process in procs:
            if process is not None:
                # Check if process is still alive
                if process.poll() is None:
                    process.terminate()  #
                    try:
                        process.wait(timeout=5)  # Wait up to 5 sec
                    except TimeoutExpired:
                        process.kill()
                        process.wait()
