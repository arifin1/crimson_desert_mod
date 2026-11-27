"""PyInstaller entry point for crimson-bag.exe."""
import sys

from crimson_bag_patcher.cli import main

sys.exit(main())
