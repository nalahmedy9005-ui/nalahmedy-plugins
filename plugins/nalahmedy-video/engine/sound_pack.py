"""Make the owner's personal sound pack from HIS sound library: the recordings of the approved video plus
alternates, with the index the sound tool reads. The audio is his; the pack is never committed to git and
never part of the community edition.

  python engine/sound_pack.py <library folder> <output folder>
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

A = "مكتبة_App_FX/SFX"
W = "AEJuice_sfx/whoosh"
D = "سطح_المكتب_sfx"


def small(n: int) -> str:
    return f"{W}/AEJuice small_whoosh_design_{n}.wav"


ROLES: dict[str, list[str]] = {
    "transition_paper": [f"{A}/PaperTurn_AP1.1264.mp3", f"{A}/PageTurnPaper_AP1.1254.mp3"],
    "transition_whip": [f"{W}/AEJuice small_whoosh_fast_{n}.wav" for n in (3, 2, 4)],
    "transition_glitch": ["سكل_المونتاج/sfx_generated/glitch/glitch.mp3"],
    "transition_flash": [f"{W}/medium_whoosh_1.wav", f"{W}/medium_whoosh_4.wav"],
    "transition_soft": [small(9), f"{W}/medium_whoosh_design_5.wav"],
    "enter": [small(4), small(1), small(3), small(2), small(5)],
    "enter_big": [f"{W}/medium_whoosh_design_3.wav", f"{W}/AEJuice small_whoosh_fast_2.wav", f"{W}/medium_whoosh_5.wav"],
    "exit": [small(11), small(6), small(8), small(7)],
    "move": [f"{W}/AEJuice small_whoosh_fast_1.wav", f"{W}/cloth_fast_whoosh_2.wav", small(10)],
    "type": [f"{D}/Keyboard/Typing Keyboard.wav", f"{D}/Keyboard/Mechanical Keyboards.wav"],
    "pen": [f"{A}/MarkerWrite_AP1.{n}.mp3" for n in (1250, 1249, 1251, 1247, 1248)] + [f"{A}/PencilWrite_AP1.1268.mp3"],
    "draw_bed": [f"{A}/PencilWrite_S08OF.377.mp3"],
    "hit_heavy": [f"{A}/ImpactWoodHit_S011IM.354.mp3"],
    "hit_box": [f"{A}/CinderBlock_AP1.1077.mp3"],
    "hit_ball": [f"{A}/BasketballBounce_AP1.1290.mp3"],
    "boing": [f"{A}/SpringBoing_S011TX.513.mp3"],
    "lens": [f"{D}/Camera/Camera Wind Lens.wav"],
    "click": [f"{D}/Mouse/Best Mouse Click.wav"],
    "riser": [f"{D}/Riser/Cinematics Riser.wav"],
    "impact": [f"{D}/Impact/Earth Spell Impact.wav"],
    "chime": [f"{D}/Magic/Chime Bells Upwards Charm.wav"],
}


def build(library: Path, out: Path) -> dict:
    missing = sorted({rel for files in ROLES.values() for rel in files if not (library / rel).is_file()})
    if missing:
        raise SystemExit("❌ missing in the library:\n  " + "\n  ".join(missing))
    out.mkdir(parents=True, exist_ok=True)
    index, names = {}, {}
    for role, files in ROLES.items():
        index[role] = []
        for rel in files:
            if rel not in names:                                          # plain ASCII names travel safely to the Mac
                names[rel] = f"{len(names) + 1:02d}{Path(rel).suffix.lower()}"
                shutil.copy2(library / rel, out / names[rel])
            index[role].append(names[rel])
    (out / "sounds.json").write_text(json.dumps({"version": 1, "personal": True, "roles": index,
                                                 "from": {v: k for k, v in names.items()}}, ensure_ascii=False, indent=1), "utf-8")
    return {"files": len(names), "bytes": sum((out / n).stat().st_size for n in names.values()), "roles": len(index)}


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    r = build(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"✅ {r['files']} sounds, {r['roles']} roles, {r['bytes'] / 1048576:.1f} MB → {sys.argv[2]}")
