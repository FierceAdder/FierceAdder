#!/usr/bin/env python3
"""Every image the README uses must exist and parse, and the ASCII head must fit its grid."""
import os
import re
import xml.etree.ElementTree as ET

from card import ROOT, data

with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
    used = set(re.findall(r"\./(assets/[\w.-]+\.svg)", re.sub(r"<!--.*?-->", "", f.read(), flags=re.S)))
assert used, "README uses no cards"
for name in used:
    ET.parse(os.path.join(ROOT, name))
    if "-dark" in name:
        assert name.replace("-dark", "-light") in used, f"{name} has no light version in the README"
bust = data("bust.json")
assert len(bust["art"]) == bust["rows"] and max(map(len, bust["art"])) <= bust["cols"]
print(f"{len(used)} cards ok")
