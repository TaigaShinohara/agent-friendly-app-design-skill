#!/usr/bin/env python3
"""Check that skill.yaml's description matches SKILL.md's frontmatter, and the description length limit.
Usage: python3 check_sync.py   (run from anywhere)"""
import os
import re
import sys

d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
skill = open(os.path.join(d, "SKILL.md"), encoding="utf-8").read()
yaml = open(os.path.join(d, "skill.yaml"), encoding="utf-8").read()
a = re.search(r"^description: (.*)$", skill, re.M).group(1).strip()
b = re.search(r'^description: "(.*)"$', yaml, re.M).group(1).strip()
errs = []
if a != b:
    errs.append("skill.yaml description differs from SKILL.md")
if len(a) > 1024:
    errs.append(f"description too long: {len(a)} > 1024")
name = re.search(r"^name: (.*)$", skill, re.M).group(1).strip()
if name != os.path.basename(d):
    errs.append(f"name '{name}' does not match directory '{os.path.basename(d)}'")
print("\n".join(errs) if errs else "OK")
sys.exit(1 if errs else 0)
