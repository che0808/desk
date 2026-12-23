#!/usr/bin/env python3
"""Build the brain map page: brain/app/map_template.html + the live routing rules -> brain/app/private/brain_map.html.

Reads mind.py without the owner's private word list, so the page holds no personal names.
"""
import json
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "mind.py"

m = types.ModuleType("mind_public")
m.__file__ = str(SRC)
exec(compile(SRC.read_text().replace('"area_terms.json"', '"no-such-file"'), str(SRC), "exec"), m.__dict__)
data = dict(
    areas={a: dict(words=sorted(m.VOCAB[a]), links=s["links"], live=s["live"], skill=s["skill"].split(", "), agent=s["agent"])
           for a, s in m.AREAS.items()},
    generic=sorted(m.GENERIC), earn=m.EARN.pattern, earnAreas=m.EARN_AREAS, everything=m.EVERYTHING.pattern, choice=m.CHOICE.pattern)
out = HERE / "private" / "brain_map.html"
out.parent.mkdir(exist_ok=True)
out.write_text((HERE / "map_template.html").read_text().replace("/*DATA*/null", json.dumps(data).replace("</", "<\\/")))
print(out)
