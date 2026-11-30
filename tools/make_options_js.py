# -*- coding: utf-8 -*-
"""Writes data/options.js from data/apex_launch_options.json.

index.html loads the data with a <script> tag (window.APEX_DATA) instead of
fetch(), because fetch() does not work when the page is opened from file://.

Usage: python3 -I make_options_js.py <apex_launch_options.json> <options.js>
"""
import json, sys

src, dst = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
with open(dst, "w", encoding="utf-8", newline="\n") as f:
    f.write("// Generated from apex_launch_options.json. Do not edit by hand.\n")
    f.write("window.APEX_DATA = " + json.dumps(d, ensure_ascii=False) + ";\n")
