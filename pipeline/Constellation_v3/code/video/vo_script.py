"""Voice-over script (for Greg to record), captions (SRT) and the timed script document for both cuts.

Lines are spoken over the scene they belong to; captions are spread over each scene in proportion to word count.
Every figure spoken is a rounded form of a number on screen (logged in video_numbers.csv).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "deliverables/video"
FULL = [
    ("Opening", 6, ["Hurricanes feed on ocean heat.", "Most of that heat goes unmeasured."]),
    ("Blind spot", 22, ["We checked every Atlantic hurricane from 2010 to 2024", "against more than a million ocean profiles.",
                        "Nearly ninety-five percent of storm positions had no measurement below the surface", "within fifty kilometers in the prior two days.",
                        "Not one rapid-intensification onset did."]),
    ("Too late", 16, ["And storms move fast.", "Six in ten rapidly intensifying storms began within two days of the first advisory."]),
    ("Drift", 16, ["Today's profiling floats drift.", "More than three quarters were over a hundred kilometers from their start",
                   "after ninety days.", "Surface drifters scatter even faster."]),
    ("Hold vs drift", 28, ["So we ran a controlled test in simulation.", "Same sixteen sensors, same ocean, seventeen real storm passages.",
                           "The only difference: hold station, or drift on real float tracks.",
                           "Sensors that held station had twenty-three percent lower upper-ocean temperature error",
                           "than the same sensors drifting, in fifteen of seventeen storm passages.", "Station keeping is ATLANTEON's design target."]),
    ("Tolerance", 14, ["How far can a node stray?", "In simulation, staying within about twenty-five kilometers of its station keeps the full gain.",
                       "Drifting floats lose a third of it within ten days."]),
    ("Cost", 15, ["Matching that gain with gliders costs roughly four to eleven times more per season.", "Drifting floats never reach it.",
                  "These costs are modeled, and node price is a planning target."]),
    ("Seasons", 10, ["Two fixed fields in the Gulf and Caribbean would have met two to three storms a season,",
                     "with about a third less error."]),
    ("Evidence", 15, ["Every verdict was set by rules written before the analysis.", "Where a test showed no gain, we report it.",
                      "Next, real sensors against real measurements.", "ATLANTEON: designed to hold station where storms grow."]),
]
SHORT = [
    ("Opening", 5, ["Hurricanes feed on ocean heat we rarely measure."]),
    ("Blind spot", 11.5, ["Nearly ninety-five percent of Atlantic hurricane positions since 2010", "had no subsurface measurement nearby.",
                        "Not one rapid-intensification onset did."]),
    ("Too late", 5, ["Most rapid intensification starts within two days."]),
    ("Hold vs drift", 13, ["In simulation, sixteen sensors holding station", "had twenty-three percent lower ocean temperature error",
                           "than the same sensors drifting,", "in fifteen of seventeen storm passages."]),
    ("Tolerance", 10.5, ["In simulation, staying within about twenty-five kilometers of its station keeps the full gain.", "Drifting floats lose a third of it within ten days."]),
    ("Cost", 8, ["Gliders cost roughly four to eleven times more for that gain."]),
    ("Evidence", 7, ["Pre-registered and labeled.", "ATLANTEON: designed to hold station where storms grow."]),
]


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build(name, scenes):
    srt, md, t0, n = [], [], 0.0, 1
    md.append(f"## {name} cut ({sum(d for _, d, _ in scenes)} s)\n")
    md.append("| # | Scene | Starts at | Length | Words | Say this |\n|---|---|---|---|---|---|")
    for k, (sc, d, lines) in enumerate(scenes):
        words = [len(l.split()) for l in lines]
        a, b = t0 + 0.4, t0 + d - 0.5
        cur = a
        for l, w in zip(lines, words):
            dur = (b - a) * w / sum(words)
            srt.append(f"{n}\n{ts(cur)} --> {ts(cur + dur - 0.05)}\n{l}\n")
            cur += dur
            n += 1
        md.append(f"| {k + 1} | {sc} | {int(t0) // 60}:{int(t0) % 60:02d} | {d} s | {sum(words)} | {' '.join(lines)} |")
        t0 += d
    (OUT / f"captions_{name.lower()}.srt").write_text("\n".join(srt))
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    doc = ["# ATLANTEON Constellation v3 video: voice-over script\n",
           "Read each scene's line as one take, at an easy pace (about 140 to 150 words a minute). Leave about half a second of "
           "silence at the start and end of each take. Name the files `full_01.m4a` to `full_09.m4a` and `short_01.m4a` to "
           "`short_07.m4a` (any common audio format is fine). Each take is placed at its scene's start time; a take that runs "
           "a little long is fine, because each scene has a short tail.\n",
           "If you would rather record one continuous take, use the start times below as your cue points.\n",
           "All spoken figures are rounded forms of the numbers on screen: 94.6% (\"nearly ninety-five percent\"), 62.5% (\"six in ten\"), "
           "78% (\"more than three quarters\"), 23.4% (\"twenty-three percent\"), 3.7x to 10.8x (\"roughly four to eleven times\"), "
           "2.6 passages (\"two to three\"), 31.8% (\"about a third\"), 66% kept after 10 days adrift (\"lose a third\"). The 25 km tolerance is exploratory.\n",
           build("Full", FULL), build("Short", SHORT)]
    (OUT / "VoiceOver_Script_v3.md").write_text("\n".join(doc))
    print("ok")
