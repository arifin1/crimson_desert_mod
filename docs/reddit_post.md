# Reddit post

Ready to paste into r/CrimsonDesert. Attach a before/after screenshot of the bag (240 vs 999 slots) as the first image. Posts with images get far more views.

---

**Title:**

I made a tool to raise the bag cap (240 → 999+), stack items to 999, and boost gear durability [PC, free, open source]

**Body:**

The 240-slot bag cap was driving me nuts, so I dug into the game files and made a small tool that lets you change it, plus a few other limits:

- **Bag size:** starting size and cap. Any inventory works: camp warehouse, wagon, ship, housing.
- **Item stack size:** everything stackable to 999, or exact values per item.
- **Gear durability:** weapons, armor, tools.
- **Item cooldowns.**

**How it works for you:** unzip, edit `config.json` in Notepad, double-click the .exe, play. It backs up the game files first, and `crimson-bag.exe revert` (or Steam's "Verify integrity") puts everything back.

**How it works under the hood:** the game checks each archive with a checksum. The tool edits the data tables in place at the exact same compressed size, then adjusts a few bytes of unused padding so the checksum still matches. The signed index files are never touched, which is why it doesn't crash on launch like naive edits do.

Single-player, tested on 2.06. Updates will probably undo it; just run it again.

Download and source: https://github.com/arifin1/crimson_desert_mod

Big thanks to NattKh, hzeemr and lazorr410, whose modding research made this possible.

Happy to take requests. The game has 130+ data tables (loot drops, shops, skills...) and I'm planning to add more.
