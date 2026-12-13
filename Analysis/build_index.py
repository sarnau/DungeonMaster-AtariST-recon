import glob, os, re, urllib.parse, datetime

GROUPS = [
 ("Provenance — the disk, the files, the reconstruction", [
  ("DM v1.2 English", "The STX floppy image decoded: tracks, sectors, the protected sector 7, and the files inside."),
  ("Six Release Comparison", "All six Pasti images decoded and diffed - 1.0a, 1.0b, 1.1, 1.2 EN, 1.2 DE, 1.3 FR - code, data and dungeon."),
  ("Data file formats", "DUNGEON.DAT and GRAPHICS.DAT container formats, derived twice over from the files and from the source."),
  ("Thing and text layout", "How thing lists hang off squares, and the text codec: the cumulative-count arrays that make it work."),
  ("graphics and maps", "The LZW and RLE decoders reimplemented in Python; every graphic exported and every level mapped."),
  ("ReDMCSB verification", "The reconstructed C source checked against the shipped binary, and what it is safe to rely on."),
  ("Decompilation status", "Progress towards C source that recompiles to a byte-identical DM.PRG."),
  ("Compiler analysis", "Which compiler built Dungeon Master, and how the answer was established from codegen fingerprints."),
  ("Megamax object format notes", "The Megamax C `.O` object file format, decoded and verified."),
  ("all four optimizations", "The four Megamax 1.2 optimizations implemented as post-passes and measured."),
  ("cmpi-to-tst rewrite", "Optimization 4 (`cmpi #0` -> `tst`) in detail."),
  ("residual codegen found", "The last remaining codegen difference between the reconstruction and the shipped binary."),
 ]),
 ("Engine core", [
  ("Memory manager", "One Malloc at start-up, never returned: the heap, the bitmap cache and the whole 156,844-byte budget."),
  ("Timeline", "467 event slots, a binary heap, and the clock that ticks eleven vertical blanks at a time."),
  ("Interrupts and timing", "Seven hooks into the Atari ST: vertical blank, two MFP timers, the raster split and the sound engine."),
  ("Floppy layer", "Four sector reads decide what disk is in the drive, and a deliberately failed write decides if it is writable."),
  ("Graphics decoder", "From a byte in GRAPHICS.DAT to a pixel: LZW, the command-stream expander, scaling and the block cache."),
  ("Input and commands", "108 command numbers, 21 mouse tables and 4 keyboard tables, and the queue between them and the game."),
  ("Save and load", "A 512-byte self-checking header, five obfuscated state blocks, and the entire dungeon written back out."),
  ("Copy protection chains", "Six independent chains - trigger, check, latch and a consequence that fires somewhere else entirely."),
 ]),
 ("The dungeon as a place", [
  ("The fourteen levels", "The whole stack: 12,087 squares, 29 staircase pairs, and the curves that run from level 0 to level 13."),
  ("Movement and falling", "Every square change in the game: the step, the cost, the speed, falling, and the scent trail behind you."),
  ("Teleporters", "179 of them, what each one moves, and the sixteen that change level."),
  ("Pits", "67 pits, three flag bits, and where every one of them lands."),
  ("Stairs", "58 stairs squares that store no destination at all, and the geometry that finds it."),
  ("Fake walls", "The only square type with no artwork of its own, and the one that refuses to close on you."),
  ("Doors", "170 doors, four sets, three bitmaps each, and what happens when one closes on your head."),
  ("Wall inscriptions", "61 inscriptions, readable from exactly one place, in an alphabet of their own."),
 ]),
 ("Sensors and mechanisms", [
  ("Sensors", "The 683 sensors: eight bytes read four ways, thirty types, and what a sensor actually does."),
  ("Pressure pads", "Floor sensors under your feet - including the ten that care which way you were facing."),
  ("Wall click sensors", "264 of the 390 wall sensors: the whole lock, keyhole and coin-slot vocabulary."),
  ("Door sensors", "Doors are the most targeted square type in the game, and no sensor ever sits on one."),
  ("Pit and fake wall sensors", "The two square types that share an open bit, and the sensors that drive them."),
  ("Teleporter and stairs sensors", "Opposite ends of the engine's design: one fully switchable, one not switchable at all."),
  ("Storage and exchanger sensors", "Fifteen sensors in the whole game: fourteen shelves and one swap."),
  ("Champion portrait sensors", "Wall sensor type 127 - twenty-four of them, all on level 0."),
  ("And-or gates", "Twenty-nine four-bit comparators wired into the walls."),
  ("Countdown sensors", "Four of them, two sharing a cell, counting in opposite directions."),
  ("Group generators", "Fifty spawners on ten levels, and the health multiplier they inherit from the map."),
  ("Projectile launchers", "Seventeen holes in the wall, thirteen of them on one level."),
  ("Alcove object exchangers", "The five wall sensor types that move objects in and out of a wall - including both Firestaffs."),
  ("Alcoves", "Three of the sixty wall ornaments, the Vi Altar among them, and the rebirth that can never happen."),
  ("Keys and locks", "Sixteen key types, forty-four keys, sixty-four locks."),
  ("Chests", "Twelve chests, eight slots, and a linked list unspooled into an array every time you open one."),
  ("Fountains", "Four fountains, one wish, and the only free water in the dungeon."),
  ("Door buttons", "One 16x9 bitmap, four places it can appear, and a click box that exists only while it is drawn."),
 ]),
 ("Creatures and combat", [
  ("Creatures", "Twenty-seven types, 303 placed by hand, and how the eight unnamed ones were identified."),
  ("Creature AI", "Four behaviours, one five-hundred-line function, and a monster that sees you better by torchlight."),
  ("Creature groups and line of sight", "Four creatures in one byte; the sight cone, the ray, and what a monster can actually see."),
  ("Attack and damage", "Two pipelines that are not each other's mirror: the champion's blow and the creature's."),
  ("Projectiles and explosions", "How a thrown dagger and a fireball are the same thing with different numbers."),
 ]),
 ("Champions", [
  ("Champions", "The twenty-four in the Hall: what a champion is made of, and every number on the character sheet."),
  ("Champion metabolism", "F331 - the survival layer: health, stamina, mana, food, water and poison, one tick at a time."),
  ("Champion mirrors", "Twenty-four wall ornaments that each recruit a champion."),
  ("Champion portraits and icons", "Graphic 26: a 256x87 sheet of twenty-four 32x29 portraits."),
  ("Champion status boxes", "Four boxes across the top 29 scanlines, drawn straight to the screen."),
  ("Spells", "Six runes, four levels, twenty-five spells, and the mana arithmetic behind them."),
  ("Spell casting area", "Three boxes out of graphic 562, each exactly the size of what it holds."),
  ("Action area", "The menu that changes size, the forty-four actions, and what decides which you are offered."),
  ("Action sets", "ACTION_SET[44] at offset 672, the whole of graphic 560, and the Firestaff's two entries."),
 ]),
 ("Objects", [
  ("Weapons", "Forty-six weapon records, their classes, and every weapon placed in the dungeon."),
  ("Armour", "Fifty-eight armour records, the shield bit, and the Lyte and Darc sets."),
  ("Potions", "Every potion type, its power, and what drinking one actually does."),
  ("Scrolls", "Thirty-five scrolls in an alphabet that exists because the engine subtracts 64."),
  ("Junk", "The largest object class - torches, keys, gems, food, and the seven types never placed."),
  ("Object icons", "How an object's icon index is found, and the sheets the icons live on."),
  ("Object aspects", "How an object looks lying on the dungeon floor, as opposed to in your hand."),
 ]),
 ("Rendering, panels and text", [
  ("Dungeon view rendering", "Four primitives, seventeen view squares, and a wall set mirrored on half of them."),
  ("Wall floor and door sets", "MAP.D selects a map's tile sets - and Dungeon Master only ever uses one of each."),
  ("Wall ornaments", "Sixty ornaments, a hundred and twenty bitmaps, eight coordinate sets."),
  ("Floor ornaments", "Nine of them plus footprints, built on a completely different plan from the wall ones."),
  ("Door ornaments", "Twelve ornaments and two masks, blitted into the door before the door is drawn."),
  ("Ornaments", "The per-map ornament budgets and the deterministic 'random' ones."),
  ("Inventory panel", "Opening an inventory does not open a window - it overwrites the dungeon view."),
  ("Message area", "Four rows of fifty-three characters, word-wrapped along the bottom."),
  ("Mouse pointer", "No hardware sprite: shape, save, draw and restore all in software."),
  ("Movement arrows", "The simplest panel on screen, and the one that does the most work per pixel."),
  ("Dialog boxes", "224x136 - exactly the viewport - and the choices they can offer."),
  ("Title screen", "One 320x200 bitmap and eighteen pre-shrunk copies of its top strip."),
  ("Entrance screen", "Three full-screen graphics, two doors, and a five-by-five dungeon built on the stack."),
  ("Endgame screens", "Two completely different screens, and what decides which one you get."),
  ("Fonts and text rendering", "The font that DEFS.H says is never used, and the one that actually is."),
  ("Text pipeline", "From a packed nibble in DUNGEON.DAT to a glyph on screen."),
  ("Sounds", "Sound effects living in GRAPHICS.DAT alongside the artwork."),
 ]),
]

have = {os.path.basename(p)[9:-3] for p in glob.glob("REPORT - *.md")}
listed = {n for _, items in GROUPS for n, _ in items}
missing = have - listed
extra = listed - have
assert not extra, extra
assert not missing, sorted(missing)

def link(n):
    return "[%s](%s)" % (n, urllib.parse.quote("REPORT - %s.md" % n))

def poster(n):
    s = open("REPORT - %s.md" % n, errors='ignore').read()
    m = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', s)
    return m[0] if m else None

out = []
out.append("# Dungeon Master (Atari ST) — analysis index\n")
out.append("%d reports, %s of prose, covering the v1.2 English release from the floppy image up to the\n"
           "design of the fourteen levels. Every number in them is extracted from `GRAPHICS.DAT`, `DUNGEON.DAT`\n"
           "or the STX disk images and cross-checked against the ReDMCSB reconstruction of the C source.\n"
           % (len(have), "{:,} bytes".format(sum(os.path.getsize("REPORT - %s.md" % n) for n in have))))
out.append("Reports marked ★ carry a full-size poster rendered from the game's own bitmaps.\n")
out.append("![the analysis](analysis_index.png)\n")
out.append("*The same index as a poster, with every one of those posters as a thumbnail — `render_index.py`.*\n")
for title, items in GROUPS:
    out.append("\n## %s\n" % title)
    for n, d in items:
        p = poster(n)
        star = " ★" if p else ""
        out.append("- %s%s — %s" % (link(n), star, d))
out.append("\n## Posters\n")
for title, items in GROUPS:
    for n, d in items:
        p = poster(n)
        if p:
            out.append("- [%s](%s) — %s" % (p, urllib.parse.quote(p), n))
out.append("\n## Data modules\n")
out.append("Each renderer is driven by a `*_data.py` module that extracts and, where the report needed it,")
out.append("reimplements the engine routine in Python so its output can be checked against the real files.\n")
for p in sorted(glob.glob("*_data.py")):
    out.append("- `%s`" % p)
out.append("\n---\n")
out.append("Generated by [build_index.py](build_index.py) on %s; the poster by [render_index.py](render_index.py)." % datetime.date.today().isoformat())
open("INDEX.md", "w").write("\n".join(out) + "\n")
print("INDEX.md written:", len(have), "reports")
