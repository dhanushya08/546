"""Runs mmr_openai.py on gpt-4o-mini and gpt-4o (key from the OPENAI_API_KEY env var).
Output is also saved to mmr_results.txt."""
import os, re, sys, io, contextlib
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
if not os.getenv("OPENAI_API_KEY"):
    sys.exit("Set OPENAI_API_KEY first.")

import mmr_openai
sys.argv = ["mmr_openai.py", "--models", "gpt-4o-mini", "gpt-4o", "--cot", "--repeats", "2"]
buf = io.StringIO()

class Tee:
    def write(self, s): sys.__stdout__.write(s); buf.write(s)
    def flush(self): sys.__stdout__.flush()

with contextlib.redirect_stdout(Tee()):
    try:
        mmr_openai.main()
    except Exception as e:
        print("ERROR:", repr(e))
open(os.path.join(here, "mmr_results.txt"), "w", encoding="utf-8").write(buf.getvalue())
print("\nSaved to mmr_results.txt")
