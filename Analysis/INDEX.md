# Dungeon Master (Atari ST) — analysis index

84 reports, 814,437 bytes of prose, covering the v1.2 English release from the floppy image up to the
design of the fourteen levels. Every number in them is extracted from `GRAPHICS.DAT`, `DUNGEON.DAT`
or the STX disk images and cross-checked against the ReDMCSB reconstruction of the C source.

Reports marked ★ carry a full-size poster rendered from the game's own bitmaps.

![the analysis](analysis_index.png)

*The same index as a poster, with every one of those posters as a thumbnail — `render_index.py`.*


## Provenance — the disk, the files, the reconstruction

- [DM v1.2 English](REPORT%20-%20DM%20v1.2%20English.md) — The STX floppy image decoded: tracks, sectors, the protected sector 7, and the files inside.
- [Six Release Comparison](REPORT%20-%20Six%20Release%20Comparison.md) — All six Pasti images decoded and diffed - 1.0a, 1.0b, 1.1, 1.2 EN, 1.2 DE, 1.3 FR - code, data and dungeon.
- [Data file formats](REPORT%20-%20Data%20file%20formats.md) — DUNGEON.DAT and GRAPHICS.DAT container formats, derived twice over from the files and from the source.
- [Thing and text layout](REPORT%20-%20Thing%20and%20text%20layout.md) — How thing lists hang off squares, and the text codec: the cumulative-count arrays that make it work.
- [graphics and maps](REPORT%20-%20graphics%20and%20maps.md) — The LZW and RLE decoders reimplemented in Python; every graphic exported and every level mapped.
- [ReDMCSB verification](REPORT%20-%20ReDMCSB%20verification.md) — The reconstructed C source checked against the shipped binary, and what it is safe to rely on.
- [Decompilation status](REPORT%20-%20Decompilation%20status.md) — Progress towards C source that recompiles to a byte-identical DM.PRG.
- [Compiler analysis](REPORT%20-%20Compiler%20analysis.md) — Which compiler built Dungeon Master, and how the answer was established from codegen fingerprints.
- [Megamax object format notes](REPORT%20-%20Megamax%20object%20format%20notes.md) — The Megamax C `.O` object file format, decoded and verified.
- [all four optimizations](REPORT%20-%20all%20four%20optimizations.md) — The four Megamax 1.2 optimizations implemented as post-passes and measured.
- [cmpi-to-tst rewrite](REPORT%20-%20cmpi-to-tst%20rewrite.md) — Optimization 4 (`cmpi #0` -> `tst`) in detail.
- [residual codegen found](REPORT%20-%20residual%20codegen%20found.md) — The last remaining codegen difference between the reconstruction and the shipped binary.

## Engine core

- [Memory manager](REPORT%20-%20Memory%20manager.md) ★ — One Malloc at start-up, never returned: the heap, the bitmap cache and the whole 156,844-byte budget.
- [Timeline](REPORT%20-%20Timeline.md) ★ — 467 event slots, a binary heap, and the clock that ticks eleven vertical blanks at a time.
- [Interrupts and timing](REPORT%20-%20Interrupts%20and%20timing.md) ★ — Seven hooks into the Atari ST: vertical blank, two MFP timers, the raster split and the sound engine.
- [Floppy layer](REPORT%20-%20Floppy%20layer.md) ★ — Four sector reads decide what disk is in the drive, and a deliberately failed write decides if it is writable.
- [Graphics decoder](REPORT%20-%20Graphics%20decoder.md) ★ — From a byte in GRAPHICS.DAT to a pixel: LZW, the command-stream expander, scaling and the block cache.
- [Input and commands](REPORT%20-%20Input%20and%20commands.md) ★ — 108 command numbers, 21 mouse tables and 4 keyboard tables, and the queue between them and the game.
- [Save and load](REPORT%20-%20Save%20and%20load.md) ★ — A 512-byte self-checking header, five obfuscated state blocks, and the entire dungeon written back out.
- [Copy protection chains](REPORT%20-%20Copy%20protection%20chains.md) ★ — Six independent chains - trigger, check, latch and a consequence that fires somewhere else entirely.

## The dungeon as a place

- [The fourteen levels](REPORT%20-%20The%20fourteen%20levels.md) ★ — The whole stack: 12,087 squares, 29 staircase pairs, and the curves that run from level 0 to level 13.
- [Movement and falling](REPORT%20-%20Movement%20and%20falling.md) ★ — Every square change in the game: the step, the cost, the speed, falling, and the scent trail behind you.
- [Teleporters](REPORT%20-%20Teleporters.md) — 179 of them, what each one moves, and the sixteen that change level.
- [Pits](REPORT%20-%20Pits.md) — 67 pits, three flag bits, and where every one of them lands.
- [Stairs](REPORT%20-%20Stairs.md) — 58 stairs squares that store no destination at all, and the geometry that finds it.
- [Fake walls](REPORT%20-%20Fake%20walls.md) — The only square type with no artwork of its own, and the one that refuses to close on you.
- [Doors](REPORT%20-%20Doors.md) — 170 doors, four sets, three bitmaps each, and what happens when one closes on your head.
- [Wall inscriptions](REPORT%20-%20Wall%20inscriptions.md) — 61 inscriptions, readable from exactly one place, in an alphabet of their own.

## Sensors and mechanisms

- [Sensors](REPORT%20-%20Sensors.md) ★ — The 683 sensors: eight bytes read four ways, thirty types, and what a sensor actually does.
- [Pressure pads](REPORT%20-%20Pressure%20pads.md) — Floor sensors under your feet - including the ten that care which way you were facing.
- [Wall click sensors](REPORT%20-%20Wall%20click%20sensors.md) — 264 of the 390 wall sensors: the whole lock, keyhole and coin-slot vocabulary.
- [Door sensors](REPORT%20-%20Door%20sensors.md) — Doors are the most targeted square type in the game, and no sensor ever sits on one.
- [Pit and fake wall sensors](REPORT%20-%20Pit%20and%20fake%20wall%20sensors.md) — The two square types that share an open bit, and the sensors that drive them.
- [Teleporter and stairs sensors](REPORT%20-%20Teleporter%20and%20stairs%20sensors.md) — Opposite ends of the engine's design: one fully switchable, one not switchable at all.
- [Storage and exchanger sensors](REPORT%20-%20Storage%20and%20exchanger%20sensors.md) — Fifteen sensors in the whole game: fourteen shelves and one swap.
- [Champion portrait sensors](REPORT%20-%20Champion%20portrait%20sensors.md) — Wall sensor type 127 - twenty-four of them, all on level 0.
- [And-or gates](REPORT%20-%20And-or%20gates.md) — Twenty-nine four-bit comparators wired into the walls.
- [Countdown sensors](REPORT%20-%20Countdown%20sensors.md) — Four of them, two sharing a cell, counting in opposite directions.
- [Group generators](REPORT%20-%20Group%20generators.md) — Fifty spawners on ten levels, and the health multiplier they inherit from the map.
- [Projectile launchers](REPORT%20-%20Projectile%20launchers.md) — Seventeen holes in the wall, thirteen of them on one level.
- [Alcove object exchangers](REPORT%20-%20Alcove%20object%20exchangers.md) — The five wall sensor types that move objects in and out of a wall - including both Firestaffs.
- [Alcoves](REPORT%20-%20Alcoves.md) — Three of the sixty wall ornaments, the Vi Altar among them, and the rebirth that can never happen.
- [Keys and locks](REPORT%20-%20Keys%20and%20locks.md) — Sixteen key types, forty-four keys, sixty-four locks.
- [Chests](REPORT%20-%20Chests.md) — Twelve chests, eight slots, and a linked list unspooled into an array every time you open one.
- [Fountains](REPORT%20-%20Fountains.md) — Four fountains, one wish, and the only free water in the dungeon.
- [Door buttons](REPORT%20-%20Door%20buttons.md) — One 16x9 bitmap, four places it can appear, and a click box that exists only while it is drawn.

## Creatures and combat

- [Creatures](REPORT%20-%20Creatures.md) — Twenty-seven types, 303 placed by hand, and how the eight unnamed ones were identified.
- [Creature AI](REPORT%20-%20Creature%20AI.md) ★ — Four behaviours, one five-hundred-line function, and a monster that sees you better by torchlight.
- [Creature groups and line of sight](REPORT%20-%20Creature%20groups%20and%20line%20of%20sight.md) ★ — Four creatures in one byte; the sight cone, the ray, and what a monster can actually see.
- [Attack and damage](REPORT%20-%20Attack%20and%20damage.md) ★ — Two pipelines that are not each other's mirror: the champion's blow and the creature's.
- [Projectiles and explosions](REPORT%20-%20Projectiles%20and%20explosions.md) ★ — How a thrown dagger and a fireball are the same thing with different numbers.

## Champions

- [Champions](REPORT%20-%20Champions.md) ★ — The twenty-four in the Hall: what a champion is made of, and every number on the character sheet.
- [Champion metabolism](REPORT%20-%20Champion%20metabolism.md) ★ — F331 - the survival layer: health, stamina, mana, food, water and poison, one tick at a time.
- [Champion mirrors](REPORT%20-%20Champion%20mirrors.md) — Twenty-four wall ornaments that each recruit a champion.
- [Champion portraits and icons](REPORT%20-%20Champion%20portraits%20and%20icons.md) — Graphic 26: a 256x87 sheet of twenty-four 32x29 portraits.
- [Champion status boxes](REPORT%20-%20Champion%20status%20boxes.md) — Four boxes across the top 29 scanlines, drawn straight to the screen.
- [Spells](REPORT%20-%20Spells.md) ★ — Six runes, four levels, twenty-five spells, and the mana arithmetic behind them.
- [Spell casting area](REPORT%20-%20Spell%20casting%20area.md) — Three boxes out of graphic 562, each exactly the size of what it holds.
- [Action area](REPORT%20-%20Action%20area.md) — The menu that changes size, the forty-four actions, and what decides which you are offered.
- [Action sets](REPORT%20-%20Action%20sets.md) — ACTION_SET[44] at offset 672, the whole of graphic 560, and the Firestaff's two entries.

## Objects

- [Weapons](REPORT%20-%20Weapons.md) ★ — Forty-six weapon records, their classes, and every weapon placed in the dungeon.
- [Armour](REPORT%20-%20Armour.md) ★ — Fifty-eight armour records, the shield bit, and the Lyte and Darc sets.
- [Potions](REPORT%20-%20Potions.md) ★ — Every potion type, its power, and what drinking one actually does.
- [Scrolls](REPORT%20-%20Scrolls.md) — Thirty-five scrolls in an alphabet that exists because the engine subtracts 64.
- [Junk](REPORT%20-%20Junk.md) ★ — The largest object class - torches, keys, gems, food, and the seven types never placed.
- [Object icons](REPORT%20-%20Object%20icons.md) — How an object's icon index is found, and the sheets the icons live on.
- [Object aspects](REPORT%20-%20Object%20aspects.md) — How an object looks lying on the dungeon floor, as opposed to in your hand.

## Rendering, panels and text

- [Dungeon view rendering](REPORT%20-%20Dungeon%20view%20rendering.md) ★ — Four primitives, seventeen view squares, and a wall set mirrored on half of them.
- [Wall floor and door sets](REPORT%20-%20Wall%20floor%20and%20door%20sets.md) — MAP.D selects a map's tile sets - and Dungeon Master only ever uses one of each.
- [Wall ornaments](REPORT%20-%20Wall%20ornaments.md) — Sixty ornaments, a hundred and twenty bitmaps, eight coordinate sets.
- [Floor ornaments](REPORT%20-%20Floor%20ornaments.md) — Nine of them plus footprints, built on a completely different plan from the wall ones.
- [Door ornaments](REPORT%20-%20Door%20ornaments.md) — Twelve ornaments and two masks, blitted into the door before the door is drawn.
- [Ornaments](REPORT%20-%20Ornaments.md) — The per-map ornament budgets and the deterministic 'random' ones.
- [Inventory panel](REPORT%20-%20Inventory%20panel.md) — Opening an inventory does not open a window - it overwrites the dungeon view.
- [Message area](REPORT%20-%20Message%20area.md) — Four rows of fifty-three characters, word-wrapped along the bottom.
- [Mouse pointer](REPORT%20-%20Mouse%20pointer.md) — No hardware sprite: shape, save, draw and restore all in software.
- [Movement arrows](REPORT%20-%20Movement%20arrows.md) — The simplest panel on screen, and the one that does the most work per pixel.
- [Dialog boxes](REPORT%20-%20Dialog%20boxes.md) — 224x136 - exactly the viewport - and the choices they can offer.
- [Title screen](REPORT%20-%20Title%20screen.md) — One 320x200 bitmap and eighteen pre-shrunk copies of its top strip.
- [Entrance screen](REPORT%20-%20Entrance%20screen.md) — Three full-screen graphics, two doors, and a five-by-five dungeon built on the stack.
- [Endgame screens](REPORT%20-%20Endgame%20screens.md) — Two completely different screens, and what decides which one you get.
- [Fonts and text rendering](REPORT%20-%20Fonts%20and%20text%20rendering.md) — The font that DEFS.H says is never used, and the one that actually is.
- [Text pipeline](REPORT%20-%20Text%20pipeline.md) ★ — From a packed nibble in DUNGEON.DAT to a glyph on screen.
- [Sounds](REPORT%20-%20Sounds.md) — Sound effects living in GRAPHICS.DAT alongside the artwork.

## Posters

- [memory_manager.png](memory_manager.png) — Memory manager
- [timeline.png](timeline.png) — Timeline
- [interrupts.png](interrupts.png) — Interrupts and timing
- [floppy_layer.png](floppy_layer.png) — Floppy layer
- [graphics_decoder.png](graphics_decoder.png) — Graphics decoder
- [input_command.png](input_command.png) — Input and commands
- [save_load.png](save_load.png) — Save and load
- [copy_protection_chains.png](copy_protection_chains.png) — Copy protection chains
- [dungeon_levels.png](dungeon_levels.png) — The fourteen levels
- [movement.png](movement.png) — Movement and falling
- [sensors.png](sensors.png) — Sensors
- [creature_ai.png](creature_ai.png) — Creature AI
- [creature_groups.png](creature_groups.png) — Creature groups and line of sight
- [attack_damage.png](attack_damage.png) — Attack and damage
- [projectiles.png](projectiles.png) — Projectiles and explosions
- [champions.png](champions.png) — Champions
- [champion_metabolism.png](champion_metabolism.png) — Champion metabolism
- [spells.png](spells.png) — Spells
- [weapons.png](weapons.png) — Weapons
- [armour.png](armour.png) — Armour
- [potions.png](potions.png) — Potions
- [junk.png](junk.png) — Junk
- [dungeon_view_render.png](dungeon_view_render.png) — Dungeon view rendering
- [text_pipeline.png](text_pipeline.png) — Text pipeline

## Data modules

Each renderer is driven by a `*_data.py` module that extracts and, where the report needed it,
reimplements the engine routine in Python so its output can be checked against the real files.

- `armour_data.py`
- `champ_data.py`
- `damage_data.py`
- `gfxdec_data.py`
- `groups_data.py`
- `input_data.py`
- `interrupt_data.py`
- `junk_data.py`
- `levels_data.py`
- `memory_data.py`
- `metabolism_data.py`
- `movement_data.py`
- `potion_data.py`
- `projexpl_data.py`
- `save_data.py`
- `sensor_data.py`
- `spell_data.py`
- `text_pipeline_data.py`
- `weapon_data.py`

---

Generated by [build_index.py](build_index.py) on 2026-12-13; the poster by [render_index.py](render_index.py).
