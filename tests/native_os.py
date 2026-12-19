"""Check real Linux thread lifetimes and the kernel's terminal state."""

import fcntl
import os
import pty
import select
import struct
import subprocess
import termios


def native(tmp, compiler, invoke, target, engine, opts):
    program = tmp / f"os-{target}"
    for source in ("threads", "terminal"):
        invoke(compiler, "build", *opts, "--target", target, f"tests/{source}.jhp", "-o", program)
        if source == "threads":
            invoke(*engine, program)
            continue
        master, slave = pty.openpty()
        try:
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 37, 101, 0, 0))
            original = termios.tcgetattr(slave)
            with subprocess.Popen([*engine, program], stdin=slave, stdout=subprocess.PIPE) as proc:
                try:
                    assert select.select([proc.stdout], [], [], 5)[0]
                    assert proc.stdout.readline() == b"ready\n", proc.poll()
                    flags = termios.tcgetattr(slave)
                    assert not flags[3] & (termios.ISIG | termios.ECHO | termios.ICANON | termios.IEXTEN)
                    assert not flags[0] & (termios.IXON | termios.ICRNL)
                    assert not flags[1] & termios.OPOST
                    os.write(master, b"\x03")
                    assert proc.wait(5) == 0, proc.returncode
                    assert termios.tcgetattr(slave) == original
                finally:
                    if proc.poll() is None:
                        proc.kill()
        finally:
            os.close(master)
            os.close(slave)
    print(f"{target} {opts or 'default'} threads, atomic handoff and raw terminal passed")
