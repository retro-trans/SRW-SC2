# Super Robot Taisen Scramble Commander the 2nd — translation project

An English fan translation of the Japanese PlayStation 2 game **Super Robot Taisen Scramble Commander the 2nd**. The supported disc is **SLPS-25750**, NTSC-J, SYSTEM.CNF version 1.07.

## Contribute

The most useful help right now is playtesting from the second map of Chapter 24 onward, which has not been checked in game yet. Proofreading and reports from a real PS2 are welcome too. Post findings in [Retro Trans on Discord](https://discord.gg/nZBZfTDfCP). Include your build number, chapter, the actions that led to the issue, and a screenshot if possible. For a wording change, include the speaker and the line you would replace.

## Play it

[English patch v0.8.0](https://github.com/retro-trans/SRW-SC2/releases/tag/v0.8.0) includes the story, tutorials, menus, battle messages, translated graphics and credits. Voices stay in Japanese.

![Battle command bar in English](work/ui/release/command-bar.png)

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), open **Automatic**, refresh the catalog, choose your clean ISO and apply the latest English patch to a new file. Supply your own clean, uncompressed ISO. Other editions and previously patched images are unsupported.

| Source | Release patch | Format |
| --- | --- | --- |
| Japanese PS2 disc SLPS-25750, 4,689,395,712 bytes | [SC2-EN-v0.8.0.xdelta](https://github.com/retro-trans/SRW-SC2/releases/download/v0.8.0/SC2-EN-v0.8.0.xdelta) | xdelta3 |

With xdelta3 3.2.0 on your PATH, put the clean ISO and downloaded patch together in a separate directory, name the source `input.iso`, and use PowerShell.

```powershell
Get-FileHash input.iso -Algorithm SHA256
xdelta3.exe -d -s input.iso SC2-EN-v0.8.0.xdelta SC2-EN-v0.8.0.iso
Get-FileHash SC2-EN-v0.8.0.iso -Algorithm SHA256
```

| File | SHA-256 |
| --- | --- |
| Clean ISO | `2ff68834cbceb45506bb7c7bf7d2a3d7f56ede33c696be28db00d5448a92b00a` |
| Release patch | `8a2466c14495b3add29ff8e4b0f92dfe7498f2be997a67b809e34c9c308ddb43` |
| English ISO | `7a919fb5750f36e4af5b2b2578a1e5034efc25e1a6221f3080a127567f0447d6` |

Back up your memory card. Tests used isolated cards in PCSX2, and saves from the untranslated game have not been tested. Boot the patched disc fresh to avoid restoring old text or graphics from an emulator state.

## Translate it

You need your own copy of the game. Put the clean ISO in the repository root as the only ISO there, edit the English files, then build and check.

```powershell
py -3.11 -X utf8 tools/inventory.py --write
py -3.11 -X utf8 tools/build.py --write
py -3.11 -X utf8 tools/verify.py
py -3.11 -X utf8 tools/verify_story.py
py -3.11 -X utf8 tools/check_disc.py --full
```

For example, edit a line in [the first Chapter 3 scene](work/translation/en/sd03_00.en.json) without changing its ID, hash or order. Check meaning against the game, revise for character voice and clarity, then proofread in context. Run `py -3.11 tools/strip_jp.py` before committing. Keep the Japanese script and game files local.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English dialogue, menus, labels and credits |
| [work/glossary](work/glossary) | Terminology and speaker names |
| [tools](tools) | Disc inventory, graphics, text insertion, checks and test routes |
| [docs/debug_tools.md](docs/debug_tools.md) | Build steps, renderer details and emulator testing |
| [docs/coverage.md](docs/coverage.md) | Text coverage, test history and outstanding checks |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | What changed in each build |

## Using these tools

The build was tested on Windows with 64-bit Python 3.11. Install the dependencies with pip.

```powershell
py -3.11 -m pip install pycdlib==1.22.0 Pillow==13.0.0 numpy==2.4.6
```

Keep Python assertions enabled. The build writes to `work/output/` and needs about 5 GB. The optional emulator checks require a separate [headless PCSX2](https://github.com/headless-emu/pcsx2) setup and local test data.

## Do not sell this

Supply your own game. You may fork, adapt and share this work for noncommercial purposes with credit. Original tools use PolyForm Noncommercial 1.0.0. The English translation, documentation and patch contributions use CC BY-NC 4.0. See [the license and attribution instructions](LICENSE.md).

## Credits

- **pow** — project lead.
- OpenAI Codex and Anthropic Claude assisted with translation, editing, tooling and emulator testing.
- [Adobe Source Sans 3](tools/fonts/source-sans-3) provides the English typefaces under the SIL Open Font License 1.1.
- [PCSX2](https://github.com/PCSX2/pcsx2) and the [headless runner](https://github.com/headless-emu/pcsx2) supported testing. [xdelta3](https://github.com/jmacd/xdelta) generates and applies the patch.
- The [Japanese strategy wiki](https://w.atwiki.jp/srwsc2kouryaku/) helped plan test routes.

## Status

All 23,656 indexed story and tutorial messages have English text. Another 697 records in the game data are left out because nothing on the disc appears to use them. The translation is machine-assisted, and full human proofreading in game is still open.

Tests in PCSX2 cleared Chapters 1 to 23, the first map of Chapter 24 and one extra battle, some with HP assists. Chapters 25 to 38, the endings and the other extra scenario have not been played. Nothing has been tested on a physical PS2, and the patch changes the game's text drawing code. See the [coverage notes](docs/coverage.md).
