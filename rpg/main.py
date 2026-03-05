#!/usr/bin/env python3
"""Entry point for the ASCII RPG."""
import sys
import signal

def _sigint(sig, frame):
    from .colors import C
    print(f'\n\n  {C.SILVER}Game interrupted. Goodbye!{C.RESET}\n')
    sys.exit(0)

signal.signal(signal.SIGINT, _sigint)


def main():
    # Check Python version
    if sys.version_info < (3, 8):
        print('Error: Python 3.8+ is required.')
        sys.exit(1)

    from .game import main_menu
    try:
        main_menu()
    except KeyboardInterrupt:
        from .colors import C
        from . import ui
        ui.show_cursor()
        print(f'\n\n  {C.SILVER}Goodbye, hero!{C.RESET}\n')
        sys.exit(0)
    except EOFError:
        pass
    finally:
        from . import ui
        ui.show_cursor()


if __name__ == '__main__':
    main()
