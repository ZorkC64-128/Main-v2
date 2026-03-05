#!/usr/bin/env python3
"""Launch the ASCII RPG from the project root."""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rpg.main import main

if __name__ == '__main__':
    main()
