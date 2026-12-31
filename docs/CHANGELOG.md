# English localization changelog

## 0.8.0
- First public release. The disc is byte for byte the same as test build 0.1.56.
- Add tools/make_patch.py. The patch now refers to scenes on the original disc instead of carrying copies of them, and shrinks from 145 MB to 2.8 MB. xdelta3 3.2.0 and 3.3.0 both rebuild the disc exactly.
- A clean copy of the repository and the original ISO rebuilds the released disc exactly.

## 0.1.56
- Draw menu labels at the font's normal width and one size per row. In 0.1.55 each word was stretched to fill its old texture box, which made the font look wrong on the status pages, Unit Pick, the command bar and other menus.
- Fix the opening crawl. Letters were still cut where its texture strips join. The 0.1.55 entry and report were wrong to call it fixed.
- Rebuild the sortie status pages and Unit Pick panel with whole words instead of joined fragments. Terrain uses Air, Spc, Gnd and Sea. Headers use Brk, Crit, Stun, RNG and MEL.
- Rebuild the battle Target Status panel the same way. Several labels there were wrong as well as cut, such as Back for Evade. Move the tactic name 20 px left so it no longer overlaps its range.
- Draw Map Items, Bonus Items and Pilot Skills Earned as single headings. The wide gaps were leftovers of the Japanese word pieces.
- Space the words evenly in the battle command bar, Free Battle headings, footers, Stats Up and intermission panels. Use Armor and Max Speed everywhere.
- Update the results screen check in tools/play.ps1. Remove tools/label_widths.json. Its limits are now options in labels.en.json.
- Only textures, layout records and two script coordinates changed since 0.1.55, apart from one text string. No new code patches. The 0.1.55 hook warning still applies to real hardware.
- Playtest: Chapter 3 cleared again and all changed screens replayed. See work/playtests/SC2-20261231-0.1.56/report.md.
- Full image comparison passed. Clean patch replay matched 7a919fb5750f36e4af5b2b2578a1e5034efc25e1a6221f3080a127567f0447d6.

## 0.1.55
- Switch to Source Sans 3, the typeface used in the first Scramble Commander translation. Semibold for text, Bold for drawn graphics. It replaces the game's own Latin glyphs in the text font and Barlow in drawn graphics. SIL Open Font License, see tools/fonts/source-sans-3.
- Use proportional spacing in dialogue and menus. Numbers drawn by the game keep a fixed pitch.
- Extend the text hooks for inserted names and centered lines. They use executable padding at 0x1e5744 to 0x1e5778 and rewrite the width function at 0x140610. Checked in PCSX2 only. Test on a real PS2 before calling this safe on hardware.
- Redraw the opening crawl, mission banners, location captions, chapter titles and menu labels. Labels stay within their previously checked widths.
- Fix leftover fragments in Equip Parts, Stats Up and the sortie status pages. Shorten the save help so its icon no longer covers a letter.
- Keep a gap between the unit name and EXP in the K.O. log with an extra E tile in font slot 2211, which no text on the original disc uses.
- Fix all 39 location captions. Neighboring texture strips now repeat four columns like the original art, so letters stay whole at the joins.
- Add tools/check_font.py, which simulates lines from the built disc and compares them with emulator captures. Update the results screen check in tools/play.ps1 for the new font.
- Playtest: Chapters 1 to 3 cleared on Easy with HP assists, one deliberate loss, menus, saves and Free Battle. See work/playtests/SC2-20261231-0.1.55/report.md.
- Full image comparison passed. Clean patch replay matched f586c41dcf3ccdc7e7035cc1427c712dd72ad6ac9fee949e9eb9b31be212f7c3.

## 0.1.54
- QA only. Record 24A and the normal escort and Hyper Wryneck battle in 24B. Add guarded HP restores for the two Ascalons on the private test card. Disc unchanged.
- QA only. Logged the Chapter 23 clear on the isolated card, including all four revised lines checked on screen. Added optional compact screenshot capture.
- Full image comparison passed. Clean patch replay matched 3ef7a8c9c62caa3f04e76cac105829533fcdecfbfb87e8d0f68920a9c3b8625f.
- QA runner accepts a trailing comma and an independent replay card for retesting earlier saves.
- Standardize references to the captive scientists in four Chapter 23 lines. Change the short save titles to Memories of Ruin and Castle of Lies. Verified Chapter 23A on 0.1.53 with no additional HP assistance.

## 0.1.53
- QA only. Added a Chapter 22 test route and logged five emulator HP restores for the last fight. Disc and patch unchanged.
- Full image comparison passed. Clean patch replay matched 2b25a5344ef8224d7d815faa23655b2c05658b8bb3ea4d6774520341f516fb6a.
- Distinguish the ancient ship of Mu from the MU faction on the HUD, map, objectives and rewards. Align the Chapter 19 save title with Just One Simple Path.

## 0.1.52
- QA only. Record the 19C and 20A routes. Correct the 18A and 19A test version in the debugger notes. Add an isolated 20A HP check for dialogue testing. Disc and patch bytes unchanged.
- Full image comparison passed. Clean patch replay matched 889b564095ce865c5ba2c15597fc77f1994a98df4dd1670e45edc54518b1fa72.
- Match two plant warnings to the CORE gauge. Revise Duke Gorgon's threat to Koji and use restricted zone consistently in the alert. Add streaming patch replay and document isolated scene checks.

## 0.1.51
- Full image comparison passed. Clean patch replay matched 69a623ffd009b4cada4d287bf1325199d6cd7e3af3988491185c5c9d827d165c.
- Clarify Surface terrain for the strait and other surface maps. Shorten Follow help to prevent two words running together in battle.

## 0.1.50
- Full image comparison passed. Clean patch replay matched 1bbca5a0492c0dcbb7a6daec103600b838f7f4e5bccf0735d44a7797c4d42945.
- Applied the upgrade gauge limit to the icon-prefixed attack list and restored the plain copies. Revised four Chapter 17A pilot reactions, including the reference to a former cadet.

## 0.1.49
- Full image comparison passed. Clean patch replay matched 4485b3b863a16f4a98510629e3b513b4fcff9650a78d1d0a7d815b10dee91aa1.
- Reserved space for two-digit quantities in Items Pick. The width change to plain weapon names did not affect the icon-prefixed copy in Status Mods.

## 0.1.48
- Full image comparison passed. Clean patch replay matched 6580326dfc0b78495b6bcd481cc0940f109b630bf23947443fc0046b13cc0a47.
- Fit 71 unit and 57 pilot labels in their Unit Mods columns without abbreviating names. Added width checks for both lists.

## 0.1.47
- Added an optional results-screen stop to the PCSX2 runner. It keeps every sampled dialogue panel and fewer idle frames to conserve space.
- Full image comparison passed. Clean patch replay matched b4ad320e4c32682201b9ae632404d5041c39a1dd28572c6cca680874d9013b9c.
- Shortened 20 battle labels in both unit lists and added a 17-character limit for the reinforcement log. Fixed the Gunner ZAKU Warrior split seen in Battle of the Dolls. Kept full reference names outside the HUD.

## 0.1.46
- Full image comparison passed. Clean patch replay matched a88069bde8ca6e39443be863e80d136f1caad4af26c89773fdd9403ad9378a0a.
- Clarified where Darkron is holding Mao in the Chapter 15B rescue scene after checking the close-up.

## 0.1.45
- Added right-stick camera input to the local PCSX2 test runner for the pursuit mission.
- Added checks for omitted entries at both ends and in the middle of every known story, tutorial and attack pointer table. All 1,816 tables passed on the rebuilt image.
- Full image comparison passed. Clean patch replay matched 6c4bd0e12b337e8fe71808ff0f0208f5ccf37666403321cfce4d99c472f2a511.
- Expanded the source scan to include rectangular dialogue glyphs. Translated 51 more attack and transformation lines and eight more story lines in Chapters 24 and 38. Preserved the changes in height within the final scenes.

## 0.1.44
- Full image comparison passed. Clean patch replay matched 07bb58c9ac68b0ffc69dbcf400689017ac376170cd78522ee81da2353096be58.
- Added tools/check_aliases.py to compare aligned descriptor copies across the full disc. All 947 references to 933 changed descriptors passed.
- Revised Anna’s reaction to the strength of the jamming and Shizuru’s warning about circuit damage in the Chapter 13 island battle.

## 0.1.43
- The PowerShell test runner now reports failed Python runs to the caller.
- Full image comparison passed. Clean patch replay matched 853bdff22520f4ed381e4c07fdb7edaa987b9718ad031b274c56c1b7e0c5730b.
- Reduced the Effects heading to 84 pixels so the radar warning has its own space in the Chapter 13C briefing.

## 0.1.42
- Full image comparison passed. Clean patch replay matched ebbc158bd9c45fab0cd64fb624aa9a7d3dcaf3ae6892ace4de121fe6dd1af426.
- Revised Buran’s taunt in Chapter 12A after comparing it with the formal use of Spacenoid in the briefing.

## 0.1.41
- Full image comparison passed. Clean patch replay matched 3ba9a4b4f448e2c2c1967fa4bdf1b41536df1c7a2711d74818dbbf109b56b077.
- Shortened both in-battle Deathscythe Hell labels after observing overlapping letters in Custom during the Cosmo Base evacuation. Kept the full name in Unit Pick, map selection and rewards. Added two mutant variants to the glossary.

## 0.1.40
- Full image comparison passed. Clean patch replay matched 11d67135343e32cd6b49ff5c81b617ced8af493df6dfaa2a6c9bf86e0813f887.
- Changed the Chapter 11A gauge from ESCAPED to DEFENSE. The counter starts at ten and falls for each breach.

## 0.1.39
- Full image comparison passed. Clean patch replay matched 81892209c7289e2cb2eecf34df8d10ce8b593d684ca03942bbf85b52a4ecefb8.
- Reserve 184 pixels for Deathscythe Hell Custom in the 16-pixel Unit Pick table. Restored the 18-pixel copy. Changed the seven-glyph combat warning to end in a colon after observing a scrambled label on Chapter 9A.

## 0.1.38
- Full image comparison passed. Clean patch replay matched e21a107e150c0fac784ce34ebe7ec8569903a6556e29c14b85b238e9cc26931f.
- Narrowed the 18-pixel copy of Deathscythe Hell Custom. This did not resolve the Chapter 9 team badge overlap. Added camera rotation and passage tracking to the Chapter 8 test controls.

## 0.1.37
- Added controller targeting for PCSX2 checkpoint tests.
- Full image comparison passed. Clean patch replay matched 8bbfe282fb3061b53657a4dabeb669482091f30efb6db7eb87f7e7540ab94700.
- Corrected nine Dotem entries in unit data, rewards, map labels and battle text after reviewing the Chapter 6 results. Kept Dolem as a separate term.

## 0.1.36
- Full image comparison passed. Clean patch replay matched 2e69b0aea8fe6dc7754f2966b161f21e943f9b38fe06c0df284c769f37b1a010.
- Standardized Bern Bunnings and Fey Chenka across story and attack labels, menus and credits. Reviewed the Chapter 10 exchange. Marked the Chapter 36 shout as dialogue. Included six opening name records in the glossary and checked 75 shared attack labels. The speaker check now covers 5,347 instances of 228 labels.

## 0.1.35
- Full image comparison passed. Clean patch replay matched 7d9c6f1944db211558ad0808bab4d394badd9962b905f39fc2d227d6e528bf24.
- Fixed the Chapter 5 Getter Liger freeze. Relocate all ten DATA02 copies of DATA08 attack descriptors and verify them independently. Added a speaker glossary and identity checks across 5,342 labels.

## 0.1.34
- Full image comparison passed. Clean patch replay matched ba6bb39860f67c6c65856642d6db848f9b0ffb43926b358724cac0e42f888cea.
- Made room for the seven map deployment restrictions in briefing and map selection. Shortened five enemy identifiers in the two HUD lists for Chapter 4 and 5 message inserts. Read HUD translations explicitly as UTF-8.

## 0.1.33
- Full image comparison passed. Clean patch replay matched 66b91a30b2fee5fbe51d386595fade147232161cf2ae13a272c7e214a61f2ff8.
- Reassembled the Combine tab and warning caption. Translated the partner distance and use count, removed repeated verbs from the partner list, and restored Lieutenant Leanica in the radar exchange. Reviewed 48 numeric differences in numbers-033.json.

## 0.1.32
- Full image comparison passed. Clean patch replay matched e0ec5b65121b84f2f1c9cd9f7163cb2ae6a75984554bdce948a354d6e3dd3e7e.
- Restored the vertical orientation of all 13 narrow mission gauges. Shortened the map Goal heading, reduced briefing list width and removed dangling Add fragments in five controls. Revised the Chapter 3 ambush, Chapter 5 sortie authority and Chapter 11 lunar outpost lines.

## 0.1.31
- Full image comparison passed. Clean patch replay matched c6262e11ba0ffad2bf01528728b7d03da380bedbe796d332756ff7b26a8a4557.
- Fixed all 39 location images by packing the visible rows as three vertically stacked strips. Added readback of the actual layout. Reassembled briefing stats, buttons, reward headings and combat log fragments after Chapter 3 testing.

## 0.1.30
- Full image comparison passed. Clean patch replay matched ec15d045e3b9546dd0d56bd56b19310377b0ca6fd94c54aa8088ff94bdbfa1f1.
- Added 26 tutorial button labels and Free Battle settings graphics. Shifted the Items texture left to keep its compact tab visible. Fixed combat log insertions for ally arrivals and XP awards.

## 0.1.29
- Full image comparison passed. Clean patch replay matched a3c40f51b13eb717672851ec9c1c0560e222081ed41065fecaa44517311e70ec.
- Translated 39 scene location captions, cast roles, studio credits and staff headings in 19 credit textures. Retained original personal attributions. Removed shared HUD sprite substitutions that broke expanded combat tabs.

## 0.1.28
- Full image comparison passed. Clean patch replay matched 99cc332374f96267929530833fb9436fea3264ef298830f94f5f414f23224098.
- Separated compact and expanded battle tabs and standardized speaker labels. Normalized 4,359 three-dot pauses in 3,764 story records to the in-game ellipsis. See editorial-028.json.

## 0.1.27
- Full image comparison passed. Clean patch replay matched 59eaa0dd459ca333153942db314fd119cfe7540e30f74acf27c0cd230e5c28f5.
- Rebuilt fixed-size DATA07 menu textures and redirected intermission sprites in DATA02. Abbreviated Cyber Beast Force to Beast Force in list views. Added separate English text for 697 unindexed occurrences.

## 0.1.26
- Full image comparison passed. Clean patch replay matched 65dce6ad68caa1296e0a7228280e169763510ecf13631cb4a838e627d036b83c.
- Added Chapters 35 through 38 and both extra scenarios, including alternate scenes and final pilot lines. Corrected Nu Gundam in the menus and Neriah Temple in Chapter 32.

## 0.1.25
- Full image comparison passed. Clean patch replay matched e1711557c2f1df6f63b9a30155d732c5006a24dfb64a6ead7f42072074afccec.
- Added Chapters 32 through 34 including the Tokyo Jupiter pursuit, the Altira battle and both paths after the fight with Blade Gainer.

## 0.1.24
- Full image comparison passed. Clean patch replay matched ecf68f78b62e8c8fa776c6702f975682407ac618cab22a680a96b708a08f8343.
- Added Chapters 29 through 31 including both rescue teams, Operation Iconoclasm and the desert mission.

## 0.1.23
- Full image comparison passed. Clean patch replay matched 2d15d43e96bfe8e5c192b3c860b611d298619e5da1626173dec05d842a209ca0.
- Added Chapters 26 through 28, including stratosphere, space fold, Axis and Daedalus operations. Confirmed the original DATA01 index has no sd27_08 entry or sector gap.

## 0.1.22
- Full image comparison passed. Clean patch replay matched ec712e6a06ebadf60a7d447065dd15ec757efaac9d7da5b8a87de2d25e56bea6.
- Added Chapters 23 through 25 including the Central Bureau, submerged ruins, city and canyon routes, and the return to South Ataria Island.

## 0.1.21
- Full image comparison passed. Clean patch replay matched 753a9d08d7abb3962ab8a95c90128050c8146845575fcbcc4fada383d34c04ea.
- Added Chapters 20 to 22, including both timed infiltration variants, the alternate Four scenes and the original musical note glyph. Standardized Gohrai Kyoretsu in battle text.

## 0.1.20
- Full image comparison passed. Clean patch replay matched f1d17192f616432b01f3acf7643ecd11b2b41842c6966182768fb40b8fec73d3.
- Added Chapters 17 to 19, corrected Jeryl spelling and replaced DEFEAT heading in all 102 shared mission atlases.

## 0.1.19
- Full image comparison passed. Clean patch replay matched d1d2f41f8a61e20655f9669e47e0d18a6c29dfd0f80a120278a59a92da10b0df.
- Translated 140 distinct mission and failure banners in 214 texture slots across 102 files. Preserved the original image sizes, palettes, draw commands and sector layout.

## 0.1.18
- Full image comparison passed. Clean patch replay matched 434965022cc8f4e1188072c203fae96a095e8726efdaa41c6e5724971df0ff08.
- Relocated Chapters 13 through 16, corrected the Hiiragi speaker labels and repointed all matching copies of shared battle descriptors. Verified the Chapter 1 clear, a save and load on the isolated card, and Chapter 2 entry on 0.1.17.

## 0.1.17
- Full image comparison passed. Clean patch replay matched 2ec37fb97ef7a19f24c32f77cd2898193bc6a0012d797bebb882118087c5d1cb.
- Relocated Chapters 10 to 12. Added larger dialogue sizes, line-height validation and preview checks. Added support for bonus battle file names.

## 0.1.16
- Full image comparison passed. Clean patch replay matched a266a50c4f2f4daaf063161e377801215261155f9f09f5cf6d8726ffc4687658.
- Added Chapters 7 to 9, including the Storm Sphere and both South Ataria Island maps. Standardized Raideen and separated the low-HP warning from the unit name.

## 0.1.15
- Full image comparison passed. Clean patch replay matched 390a0671d7bf03f2b64eb80e2f711b8725fc800f8aecacfd09f1745f6d9f878c.
- Added both Junius Seven battles and the Tokyo Jupiter operation, including alternate scene files. Narrowed the Type and EN headers.

## 0.1.14
- Clean xdelta replay matched SHA-256 47abdc3156b8118ff976e3884631998003c30cee80774c6ab4efa8ca99a04fc4. All unrelated bytes matched the source.
- Relocated Chapters 3 and 4, including both Chapter 4 battles. Shortened combat stat labels.

## 0.1.13
- Reapplied to the original disc and verified b6299531b2257c51e5f8fd948f3afea856cbca78b12a08c9431da82e99c23075.
- Added short chapter titles and save status fields in both card copies and longer names in the results archive. Repointed both bonus.dat descriptors.

## 0.1.12
- Reused translations and added intermission, Free Battle and briefing text for 10,069 pooled records. Confirmed that terrain and difficulty no longer overlap at map selection. Verified patch round trip f63ee368c3bcf7142b82072cfbd12c908bab4c8ec8fd0bbda03e8d53bd07581d.

## 0.1.11
- Loaded the new map interface and entered the first battle. Area and difficulty fields overlap. Verified patch round trip 1d0ebdf37ca752cde2c32192d3ff59262d9f7b33eebc573c141c98aac9e4a702.
- Added 116 second battle script records and 393 map selection records. Corrected the inventory to include mixed-width command sequences. DATA02 now has 11,514 source occurrences, including some whole names previously recognized only as suffixes.
 
## 0.1.10
- Patch round trip matched 1f903ea06d8d787ddb66f0a4815b086ac52dde1a26b4db8ecac9aec4ddbe7bd2.
- Translated 228 victory, defeat and progress entries in 67 map files. Moved the percent sign into the armor piercing label and shortened the retreat tag.

## 0.1.9
- Applied 7,834 matching text references to three DATA02 menus. Tested the battle log, route commands and attack selection in the special attack tutorial. A percent sign was still overlapping a value.
- Patch round trip matched 2bdbdc7e953ed7ef8dd8d387c0bd9871f9cd5f18640e5161221b87f0e8a27f3a.

## 0.1.8
- Added 999 DATA01 combat UI records and 2,291 DATA08 regular weapon labels. Tested the Grand Dasher stats and no-target warning. Dynamic log fields and the percentage sign still overlap.
- Reapplied xdelta and verified e74c6ab984296cf6d3002fee12d2967b89c567b5d3de83621a86a1a2a28be110.

## 0.1.7
- Repacked 112 indexed DATA08 attack members with 6,950 pilot name and caption records. Left the two unindexed placeholders alone. Verified the flight and special attacks menu and demonstration in PCSX2. The command HUD remains Japanese.
- Patch round trip matched 82a96f53e13ef940b2fc9dce5bd469e003d16e91c54c17eb990f07df870e5f8c.

## 0.1.6
- Added 235 tutorial records, completing all 342 identified records in the five tutorial groups. Checked Basic Controls and the right stick prompt during the animated demonstration. Other lessons still need gameplay review.
- Patch round trip matched a3d17c842a47d906d3588413c0ecd58baf907c430387abbdf10f1c230dca9a59.

## 0.1.5
- Verified the tutorial prompt and both upper and lower combat dialogue boxes in PCSX2. Patch round trip matched 24c3eaff4eaa4ebfc7d0c057cef5aa156cf6c31e00f35e00989a61f72986788a.
- Added 107 records for the tutorial prompts, lesson selection and four basic lessons. Added the first 57 in-battle scenario records. The loader now supports descriptors in DATA02 and the relocated DATA09 header.
 
## 0.1.4
- Reapplied the xdelta to a clean copy and verified SHA-256 cad3c59321ec18478e6db9cdfb41b0c9b6d7ac50090ff4eab9cc7aba11f3db29.
- Added translations of 610 hit, defeat and friendly-fire lines in DATA07. Each new message follows the old one in its own sector. Kept the original script and changed the record pointer and member length.

## 0.1.3
- Replaced all 38 opening crawl lines inside the original eight textures. Checked the beginning, middle and end in PCSX2. Added 300 records for sd02_01 through sd02_05. The new batch passed image readback. In-game checks are still pending for those conversations.
- Verified the xdelta against a clean original. Rebuilt SHA-256 2c2465625e3c39db1f9dd2375e1e3c6e445cc18fea90cbecfa9db3eba4e39472.

## 0.1.2
- Moved the DATA09 tutorial archive into disc padding, retaining its original contents first, then added expanded scenes. Updated the ISO9660 and UDF metadata, DATA01 index, and member pointers. Added a single apostrophe from the game's existing quotation mark.
- Translated 270 scene records in sd01_00 through sd01_03. Checked the first exchange and progression into Keiji's crash site. Verified tutorial selection in a separate boot.
- Verified the xdelta against a clean original. Rebuilt SHA-256 393d4338ed7f7e5c72e6772d600bb8e6567896fc201e8b72f549c700ed97e9c2.

## 0.1.1
- Added four difficulty descriptions and 20 option records. Adjusted text widths after checking the camera, HP and audio rows on the PS2 options screen.
- Verified the 120 record references in docs/inserted.json and confirmed all bytes outside the six patch regions matched the source.
- Reapplied the local xdelta to the source and verified SHA-256. No public release.
- Drafted 25 records for sd01_00 separately. No story changes in this build.

## 0.1.0
- Identified the Japanese PS2 image, scanned positioned text, mapped the built-in Latin glyphs, and added extraction, build, renderer preview, tracing and headless test tools.
- Added proportional advance support for the two memory card tables and explicit spaces for the four title hints. Verified both Yes and No highlights and cycled through the title menu.
- Retained the verified xdelta only. Reconstructed image SHA-256 01bbc9869d53117dcc775be707a96015ddce92301d9d2f17596aa9cdf68f84ca.
