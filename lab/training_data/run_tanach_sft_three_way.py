#!/usr/bin/env python3
"""Run the checked-in, compressed Tanach.us three-way builder/validator."""
from pathlib import Path
import gzip

source = Path(__file__).with_name("prepare_tanach_sft_three_way.py.gz")
code = gzip.decompress(source.read_bytes()).decode("utf-8")
namespace = {"__name__": "__main__", "__file__": str(source)}
exec(compile(code, str(source), "exec"), namespace)
