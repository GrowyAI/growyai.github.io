# -*- coding: utf-8 -*-
import json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent
m = json.loads((HERE / "audio_manifest.json").read_text(encoding="utf-8"))
has = set(m["pieces"])

chars = "何食其科而语上切干春识吧曾罢包去是位完以"
batch_segs = set()
for ch in chars:
    d = json.loads((HERE / ("AUDIT_CHAR_%s_decisions.json" % ch)).read_text(encoding="utf-8"))
    a = [x for x in d if x["id"] in has]
    n = [x for x in d if x["id"] not in has]
    batch_segs |= {(x["id"], x["li"]) for x in a}
    if d:
        print("%s: 应改%d 有音频%d 无音频%d" % (ch, len(d), len(a), len(n)))
print("本批唯一段合计", len(batch_segs))

all_segs = set()
total = audio_cnt = noaudio_cnt = 0
for f in glob.glob(str(HERE / "AUDIT_CHAR_*_decisions.json")):
    ds = json.loads(Path(f).read_text(encoding="utf-8"))
    total += len(ds)
    for x in ds:
        if x["id"] in has:
            audio_cnt += 1
            all_segs.add((x["id"], x["li"]))
        else:
            noaudio_cnt += 1
print("累计应改", total, "有音频", audio_cnt, "无音频", noaudio_cnt, "去重唯一段", len(all_segs))
