Crimson Desert Game Data Mod
============================

Changes the bag size, inventory limits, item stack sizes, gear durability
and item cooldowns in Crimson Desert (PC, game version 2.06).
Unofficial fan tool. Single-player only. Use at your own risk.

HOW TO USE
1. Close the game.
2. Double-click CrimsonDesertMod.exe.
3. Set the values you want:
   - Inventories tab: double-click an inventory (Character is your bag).
   - Items tab: stack size, durability and cooldown for every item,
     or double-click an item for an exact value.
4. Click "Apply to game".
5. Start the game.

The tool backs up every game file before it changes it. Your settings
are saved in config.json and load again next time.

UNDO EVERYTHING
Click "Revert game to original" in the window, or use Steam:
right-click the game > Properties > Installed Files >
"Verify integrity of game files".

AFTER A GAME UPDATE
Updates usually undo the changes. Open the window and click
"Apply to game" again.

WITHOUT THE WINDOW
Edit config.json in Notepad, then double-click crimson-bag.exe and
type y. To undo, open a terminal here and run: crimson-bag.exe revert

MORE COMMANDS
    crimson-bag.exe status --all     show every inventory's slot limits
    crimson-bag.exe stack 999        every stackable item stacks to 999
    crimson-bag.exe dump --items -o all.json
                                     write every item's current values
    crimson-bag.exe --help           list all commands

WINDOWS SMARTSCREEN / ANTIVIRUS
The .exe is built with PyInstaller and isn't code-signed, so Windows
may warn about it. Click "More info" > "Run anyway". The full source
code is on GitHub:
    https://github.com/arifin1/crimson_desert_mod
