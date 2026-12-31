# Local build and debug guide

Run at the project root with 64-bit Python 3.11, Pillow and pycdlib. Keep the original ISO in the root. Generated source records and playtest folders stay local. The scripts assume normal Python assertions are enabled.

```powershell
py -3.11 tools/inventory.py
py -3.11 tools/inventory.py --write
py -3.11 tools/build.py
py -3.11 tools/build.py --write
py -3.11 tools/inventory.py --built --write
py -3.11 tools/verify.py
py -3.11 tools/verify.py --write
py -3.11 tools/verify_story.py
py -3.11 tools/check_disc.py --full
py -3.11 tools/coverage.py
```

The preview command is build.py without --write. It saves work/ui/preview.png. Compare with card-original.png and card-en.png. Preview positions approximate the native display. The background and icon palette are simplified. The build redraws the Latin tiles with Source Sans 3 and copies the original into work/output before editing the copy. Set SC2_OUTPUT to build in another folder. A later run there restores only the ranges listed in the .ranges file. The inventory exports SupNN.json and SC2NN.json under work/source. Each record includes the original glyph commands and a digest. The scanner round-trips each recognized command stream. To inspect a source occurrence, use the ID from docs/inserted.json.

```powershell
Get-Content -Raw work/source/Sup02.json | ConvertFrom-Json | Where-Object id -eq '02:00019570'
$disc=(Get-Item work/output/*.iso).FullName
./tools/play.ps1 -Disc $disc -Steps '1200,5 left,30,5 circle,250,5 start,150,5 start,150,5 start,150,5 start,180,5 down,60,5 start,200,5 start,150,5 start,180,5 down,60,5 down,60,5 down,60,5 circle,300,5 down,45,5 down,45,5 down,45,5 up,30,5 up,30,5 up,30,5 circle,300,300,300,5 up,40,5 circle,300,300,300,300,300'
$bios=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'PCSX2\bios\scph39001.bin'
py -3.11 tools/probe.py $bios
```

The [headless PCSX2 fork](https://github.com/headless-emu/pcsx2) uses temporary sessions with no speaker output. The Python context closes only its own session. Set PCSX2_GSRUNNER to its pcsx2-gsrunner folder. No debugger port or persistent memory card is required. The probe searches for the Slot 1 glyph pattern and watches EE 0xad26e0 in this boot configuration. Confirm the runtime match before relying on that address. Text draw loop 0x140bb4 reads flags from s7. The jump at 0x140f3c uses padding at 0x1e5744 and returns at 0x140f44. The jump at 0x14101c handles inserted text through 0x1e5760 and returns at 0x141024. When Y holds 0x5343, X is the advance. The width function at 0x140610 applies the same rule for centered and right-aligned lines. Other glyphs retain the original width path. These hooks have not been tested on a real PS2. Title and difficulty use a separate fixed-point format.

Glyphs start at DATA07+0x3913800. The 4-bit pixels use low nibble first, 12 bytes per row, 20 rows. Text commands are little-endian IIHHHH, fields for flags, glyph offset, width, height, X and Y. Flag 16 begins another line. A 0xffff word followed by zeros ends the stream. Unresolved thread state, input code, event interpreter and scratch space preclude safe hot reload and arbitrary scene injection. Temporary states are used for debugging only. play.ps1 accepts save-tag and load-tag steps bound to the disc file name, and stick=0/127 for analog control. Use -TestCard for isolated persistent storage under work/source/cardqa.

## Font check

tools/ofl_font.py draws the tiles. tools/check_font.py confirms that only those tiles changed, compares the atlas in a RAM dump at 0x8152c0 with the disc, then simulates dialogue from the disc and correlates it with captures. Pass member:record=capture pairs. It writes work/ui/font-comparison.png.

```powershell
py -3.11 tools/check_font.py boot.ram sd01ga00:0=capture.png
```

Slot 2210 holds the apostrophe and slot 2211 an E with a leading gap. No text on the original disc uses either.

Location captions are three 256-pixel strips drawn 252 pixels apart. The last four columns of a strip must equal the first four of the next.

The battle Target Status panel opens from the pause screen with SELECT, then right. Its records are in archive 1 at 0x10fa02 to 0x110102. The tactic name and range positions are script values at 0xb40b6 and 0xb415a in sixteenths of a pixel.

## Patch commands

Use xdelta3 3.2.0 with fresh destination names. Create the release patch with tools/make_patch.py. A plain xdelta3 run gives a working patch of about 145 MB, but it carries copies of original scenes that the build moved. All patches take the original Japanese ISO as input.

```powershell
$source=(Get-Item *.iso).FullName
py -3.11 tools/make_patch.py xdelta3.exe $source work/output/SC2-EN-v0.8.0.iso work/source/test.xdelta
xdelta3 -d -s $source work/output/SC2-EN-v0.8.0.xdelta work/source/check.iso
Get-FileHash work/source/check.iso
```

Compare the result with coverage.md.

## Scenario records

Use docs/dialogue.json for the map from source occurrence to member, descriptor archive, reference word and new member-relative offset. The sector is relative to the built DATA09 extent. Check the English files against the original record hashes. Never count all the new records found in the built scan as additional unique translations. Original members and internal pools are retained.

story.py writes the expanded archive into DUMMY0 at LBA 0x1159. The first sector still indexes tutorials. Compare both filesystems with verify_story.py. check_disc.py checks the crawl, reaction pools, file entries and descriptors against the expected bytes, then compares all other regions with --full. The movie.py extraction and review_queue.py readings are for private review only. Do not use automated readings as dialogue.

Chapter 1 QA on 0.1.15 and the original disc found live HP in EE RAM at 0x4d6b34 for Habakiri, 0x4d9ea4 for Dancouga and 0x516ff4 for the first Hizack. Records are 0x3370 bytes apart. Maximum HP follows at +8. Test only on matching game states. Read-only checks on the post-combat snapshots showed three zero-HP enemy slots.

## First clearance and card round trip

On build 0.1.17 with the test card and Normal difficulty, use the sequence in tools/ch01-steps.txt. It combines input segments tested with save states. This exact uninterrupted sequence still needs retesting. Use Route (Move First) and reach the southeast checkpoint before Dancouga eliminates the first group. Verify the Jabber reinforcements line and the withdrawal event. Skipping this checkpoint left six kills and no victory on both images. After rewards and the final cutscene, choose the bottom intermission option to save. The project QA card now contains the Chapter 1 clear in file 01. Preserve it. tools/load-ch01-steps.txt starts from boot and reloads this file.

```powershell
$disc=(Get-Item work/output/*.iso).FullName
./tools/play.ps1 -TestCard -Disc $disc -Steps (Get-Content tools/load-ch01-steps.txt -Raw).Trim()
```


## Fixed menu graphics

labels.py edits DATA07 menu textures in place. The translation file records the original SHA-256, texture tag offset and half-open source rectangle. A leading tilde marks a blur layer. PSMT4 direct uploads use low nibble first. For textures tagged 0x1b with dimensions 128 by 64 and format zero, reuse the 256 by 256 crawl permutation. Confirm with a round trip before editing. work/ui/menu-*.png shows intensity, without the in-game palette.

A region can end with an options object: align (l, c or r), x (left edge of the ink), em (font size), base (baseline) and max (narrowest box, in pixels). Labels keep their natural width at 90 percent. Only max or a region that is too small narrows them further, and labels.py --write lists those below 80 percent. The crawl tiles hold 254 by 254 pixels with a repeated edge.

Some strings are assembled from fragments shared across screens. For these, sprites.en.json holds the original bytes and the new texture page, U, V, width, height and destination X and Y. The offset points to the page as a 16-bit little-endian value, two bytes before U. Preserve palette, blend, frame count, draw order and script length. Check both collapsed and expanded states. Substituting an entire English phrase in a tile shared by multiple words can break otherwise correct screens. The HUD menu begins at page 72. The intermission layout at DATA02 0x7fd000 also uses 72 as its first page.

## Campaign checks

Use watch-20 in a play.ps1 sequence with -TestCard to sample a battle 20 times. It advances with Circle on recognized green story boxes at 640 by 480. Read the snapshots before continuing. This mode cannot distinguish yes/no prompts from ordinary lines if the green panel stays up. Avoid using it on card menus. The isolated card selects the latest save by default. Move to the intended file when replaying old routes.

Use py -3.11 tools/qa_units.py path-to-state.p2s on local battle states. Install zstandard for PCSX2 states using ZIP method 93. This is a read-only approximation for SLPS-25750. It reads HP and XYZ from candidate unit records in EE RAM. Y increases downward. Some slots may be stale, especially through cutscenes. Use --boarding only during Chapter 2. In the confirmed approach, the final manual flight took the distance from 73 down to 50.

Use py -3.11 tools/speakers.py to compare source name hashes with the speaker label glossary. Use --write only after reviewing name changes. This checks consistency, not character identity. See docs/coverage.md for a mission-local descriptor regression. The mission_offsets array in docs/attacks.json lists the copies in DATA02.

With the movement route cursor open on SLPS-25750, aim=559/482 targets the first Chapter 8 passage. The argument is X/Z in world units. The helper reads three floats at EE 0x48fd90, computes the analog stick vector and uses up to six attempts, including a short initial movement to estimate camera rotation. It only moves the controller. Confirm the screenshot before using the route. Map rotation, terrain, boundaries or a moving checkpoint can invalidate the target. In Chapter 8 the first marker and six surrounding points start at 0x5ae510 with a stride of 0x30. Other passage centers include -547/493, 599/-601, -49/38 and 106/589.

Chapter 8 only, while the movement cursor is open, aim=passage reads the point index at 0x3df358. The corresponding XYZ triple begins at 0x5adfa0 + 48 times the index. Observed 29 at the first checkpoint, 15 after Koji, 22 after Goh, 43 after Tetsuya. A matching value was also observed at 0xc54904. A timed shift can change the index without an escape. shift-32 samples like watch-32 until the marker changes and dialogue ends or the sample limit is reached. Check RT messages and the remaining roster to establish who escaped.

For Chapter 9A states use --fleet with tools/qa_units.py. Seven stationary ship records start at marker 15. A ship can stop firing before all six fields reach zero. Treat the event dialogue and mission result as authoritative.

The Chapter 11A defense gauge is a count of breaches remaining. In snapshots for SLPS-25750, 0xc270f8 holds 10, 0xc270fc holds the remainder, and 0xc33d0c reached 34 in both English and Japanese tests. Use qa_units.py to look for three stationary 8,000 HP Hambrabis near X -1170 Z 410 after Yazan withdraws. They were outside the team radar. The remaining HP in withdrawn slots is stale.

In tools/play.ps1 the input 45 camera=0/127 holds the right analog stick left for 45 frames. Use it after selecting Follow to bring an enemy into view and verify the red crosshair. The corresponding left stick input is stick=0/127. The runner now holds either stick through steps longer than 600 frames.

On build 0.1.56, until-N works like watch-N and stops early at the rendered English results screen. It records each dialogue sample and every fourth other sample plus the final frame. The check counts bright pixels in Bonus, Rank and Next at 640 × 480. A changed layout may reach the sample limit instead. This option never confirms a result or writes to the card.

### Chapter 18A scene checks

The unassisted QA card under work/source/cardqa contains file 29, Chapter 17 clear. Copy that directory once to work/source/scenecard for dialogue branch testing. Use -TestCard -SceneCard for that copy. Only in the strait on 0.1.51, after loading a battle checkpoint, the escort18 input saves before.p2s in the capture folder and enables HP restoration during sampled steps for the rest of that session. The five ally HP addresses start at EE 0x4d6b34 with stride 0x3370. For the Freedom, Habakiri, Combattler V, Dancouga and Strike Rouge team, EE 0x1adc30 sums nine part records. EE 0xc31304, 0xc31600 and 0xac71cc mirror total HP. Read the list at 0x1142bb0 with stride 80 and pointer offset 28. The ninth part points at 0xb3c740, with descriptor 18098304. Restore only this part at offset 84 (max 10000 of 28000 total), leaving all other parts and event triggers alone. On other rosters the ship object can move. If still alive below 65%, restore to maximum. Log sample number, address and before/after bytes to hp.log and check readback. Never apply this input in a menu, other stage or regular gameplay. Reload the original checkpoint without escort18 to reproduce normal difficulty. The disc and xdelta never include this test aid. Any saves descended from this branch need explicit attribution.

### Factory scene checks

Only during the Chapter 19A factory defense with the party from 1798689309081364400/73.png, use plant19 on the isolated 0.1.51 scene profile after loading an active battle checkpoint to restore the plant core at 0x919b54 (descriptor 19246640). This option leaves the pilots alone. The original core HP is 20000. See the corresponding before.p2s and hp.log in the capture directory.

### Patch replay without a temporary image

Run py -3.11 tools/replay_patch.py <xdelta3.exe> <original.iso> <patch.xdelta> <built.iso>. It compares each block of decoded output with the built disc, checks EOF and reports the SHA-256 of the decoded bytes.

### 20A isolated boss scene

Use only with build 0.1.52, -TestCard -SceneCard and the checkpoint load-a2030,pair20,until-88. tools/ch20a-route.txt records the input segments up to this checkpoint. The pair20 step saves before.p2s, checks the three starting HP values (18928, 6764 and 48909) and requires the 80000 boss maximum. During battle sampling it restores either Mazinger from positive HP below 35 percent to its recorded maximum (30400 or 28800). The log records the original and replacement bytes at 0x4d6b34 and 0x4d9ea4. The tool checks each write. The original unassisted test card is separate. Label subsequent saves as assisted campaign progress.

The optional ruins22 step in tools/ch22-assisted.txt is for the 0.1.53 scene card alone. After the Star of Ra Mu event, check current Raideen, Getter Dragon and Barao HP (786, 1183, 38145), save before.p2s, then restore live allies below 35% with matching maximum HP while Barao has 80000 maximum HP. Check work/ui/1798697165434594200/hp.log for five write/readback pairs. Omit the step for normal combat.

Use -TestCard -ReplayCard to boot a copy of the private test card in work/source/replaycard/memcards/Mcd001.ps2. Make a fresh copy when the scene runner is closed. Replay and scene profiles are mutually exclusive per process. Give snapshots distinct names. Only -SceneCard accepts assisted steps. A trailing comma in the input sequence is ignored.

Prefix controller sequences with compact, to retain all sampled story panels, aim images, watch samples and snapshots at save points but omit ordinary intermediate input images. This samples every sixteenth idle frame group in until mode. The default remains unchanged.

6,662 duplicate numbered runner PNG captures in work/ui were hard-linked after exact byte comparisons, saving 1,809,531,074 bytes. Treat numbered evidence as read-only. Save annotations under new names to avoid changing another linked capture.

For 0.1.54 only, duel24 requires -TestCard -SceneCard and checks Billbine at 4199, Dancouga at 10406 and both Ascalons at 38000. Saves before.p2s and logs each HP write. Restore surviving player units with matching maximum below 70 percent during watch or until, including the initial check. Dunbine is excluded. No writes to guest allies or enemy slots. This is for dialogue verification after Todd only. Omit duel24 to test normal gameplay.
