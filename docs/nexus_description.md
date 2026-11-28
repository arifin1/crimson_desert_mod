# Crimson Desert Game Data Mod: Bigger Bag, Stack Sizes, Durability, Cooldowns

Ready-to-paste text for a Nexus Mods page. Nexus uses BBCode; convert the headings to `[size=5][b]...[/b][/size]` if you want bigger titles.

---

**Short summary (Nexus "brief overview", max 350 characters):**

Raise the bag cap from 240 to up to 65535 slots, make items stack to 999, give gear more durability and cut item cooldowns. Easy settings window. Backs up everything and reverts with one click. Game version 2.06.

---

**Description:**

Tired of a full bag? This tool edits Crimson Desert's game data so you decide the limits.

**What you can change**
- **Bag size:** set the starting size and the cap. The vanilla cap is 240; set it to 999 or more.
- **Other storage:** camp warehouse, wagon, ship, housing storage, DLC warehouses. Every inventory in the game.
- **Stack sizes:** every stackable item to 999 (or any number), or set single items exactly ("Arrow": 5000).
- **Gear durability:** weapons, armor, shields and tools. Vanilla weapons have 100, armor 25 to 40.
- **Item cooldowns:** shorten or remove item cooldowns.

**How to install**
1. Close the game.
2. Unzip anywhere.
3. Double-click CrimsonDesertMod.exe.
4. Set your values: bag and storage sizes on the Inventories tab; stack size, durability and cooldowns on the Items tab. The window shows every item's original and new value before you apply.
5. Click "Apply to game" and play.

Prefer files? Edit config.json in Notepad and double-click crimson-bag.exe instead.

**How to uninstall**
Click "Revert game to original" in the window, or use Steam's "Verify integrity of game files".

**Good to know**
- **Bag size formula:** start + the expansions you've bought, up to the cap. With start 600, cap 999 and 190 expansions bought, you get 790 slots.
- **Backups:** the tool backs up every file before changing it and checks its own work.
- **Game updates:** updates usually undo the changes. Run the tool again after updating.
- **Single-player only.** Tested on game version 2.06.
- **SmartScreen:** the .exe isn't code-signed, so Windows may warn. Click "More info", then "Run anyway". The source is on GitHub, and you can build it yourself.

**How it works (for the curious)**
The game checks every archive against a checksum. The tool edits the data tables in place, keeps them the exact same compressed size, and adjusts unused padding so the archive's checksum stays identical. No signed index file is touched.

**Source code and issues:** https://github.com/arifin1/crimson_desert_mod

**Credits:** thanks to the Crimson Desert modding community for the format research: NattKh (save editor, CrimsonDesertModdingTools), hzeemr (CrimsonForge) and lazorr410 (crimson-desert-unpacker).

---

**Tags to pick on Nexus:** Gameplay, Inventory, Items, Utilities, Tweaks
