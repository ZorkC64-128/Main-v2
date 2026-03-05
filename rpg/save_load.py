"""Save and load game state to JSON."""
import json
import os
from pathlib import Path
from .colors import C

SAVE_DIR = Path.home() / '.ascii_rpg_saves'
MAX_SLOTS = 3


def _ensure_dir():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)


def _slot_path(slot: int) -> Path:
    return SAVE_DIR / f'save_{slot}.json'


def save_game(player, slot: int = 1) -> bool:
    _ensure_dir()
    try:
        data = player.to_dict()
        with open(_slot_path(slot), 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f'{C.BRED}Save failed: {e}{C.RESET}')
        return False


def load_game(slot: int = 1):
    from .character import Player
    path = _slot_path(slot)
    if not path.exists():
        return None
    try:
        with open(path) as f:
            data = json.load(f)
        return Player.from_dict(data, None)
    except Exception as e:
        print(f'{C.BRED}Load failed: {e}{C.RESET}')
        return None


def list_saves() -> list:
    """Return list of (slot, info_str) for existing saves."""
    saves = []
    for slot in range(1, MAX_SLOTS + 1):
        path = _slot_path(slot)
        if path.exists():
            try:
                with open(path) as f:
                    data = json.load(f)
                info = (f'{C.GOLD}{data["name"]}{C.RESET} '
                        f'{C.SILVER}({data["class"]}){C.RESET} '
                        f'{C.BYELLOW}Lv.{data["level"]}{C.RESET} '
                        f'@ {C.BCYAN}{data.get("location","?")}{C.RESET}')
            except Exception:
                info = f'{C.BRED}(corrupted){C.RESET}'
            saves.append((slot, info))
        else:
            saves.append((slot, f'{C.SHADOW}[Empty]{C.RESET}'))
    return saves


def delete_save(slot: int) -> bool:
    path = _slot_path(slot)
    if path.exists():
        path.unlink()
        return True
    return False
