Crimson Desert Game Data Mod
============================

Changes the bag size, inventory limits, item stack sizes, gear durability
and item cooldowns in Crimson Desert (PC, game version 2.06).
Unofficial fan tool. Single-player only. Use at your own risk.

HOW TO USE
1. Close the game.
2. Open config.json in Notepad and set the values you want.
   Delete any line you don't want to change.
3. Double-click crimson-bag.exe and type y to confirm.
4. Start the game.

The tool backs up every game file before it changes it.

UNDO EVERYTHING
Open a terminal in this folder and run:
    crimson-bag.exe revert
Or use Steam: right-click the game > Properties > Installed Files >
"Verify integrity of game files".

AFTER A GAME UPDATE
Updates usually undo the changes. Double-click crimson-bag.exe again.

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
