"""Turn Python frame objects into readable stack strings.

Every running function has a *frame*. A frame knows:
  - frame.f_code   -> the code object (function name, file, first line)
  - frame.f_lineno -> the line it is running right now
  - frame.f_back   -> the frame of the function that called it

Following f_back from the innermost frame walks up the whole call stack.
"""

import os


def frame_label(frame):
    """Name one frame, for example 'fib (cpu_demo.py:12)'.

    We use the line where the function starts (co_firstlineno), not the
    line it is on right now, so all samples of one function add up together.
    """
    code = frame.f_code
    filename = os.path.basename(code.co_filename)
    return f"{code.co_name} ({filename}:{code.co_firstlineno})"


def stack_of(frame):
    """Return the call stack as one string, outermost function first.

    Functions are joined with ';', the "collapsed stack" format that
    flame graph tools such as speedscope can read later on.
    """
    labels = []
    while frame is not None:
        labels.append(frame_label(frame))
        frame = frame.f_back
    labels.reverse()  # we walked inside-out, so flip it
    return ";".join(labels)
