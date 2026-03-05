# ASCII RPG: Chronicles of the Fallen Realm

A beautiful, colorful, full-featured terminal RPG built in pure Python.

## How to Play

```bash
python3 play.py
```

Requires Python 3.8+. No external dependencies — just pure Python with ANSI colors.

## Features

### 4 Unique Character Classes
| Class | Strengths | Starting Skills |
|-------|-----------|-----------------|
| ⚔ Warrior | High HP/DEF, powerful melee | Power Strike, Shield Bash |
| ✦ Mage | High INT/MP, devastating spells | Fireball, Ice Shard |
| 🗡 Rogue | High SPD/LCK, critical strikes | Backstab, Poison Blade |
| ✙ Paladin | Balanced, heals and holy damage | Holy Strike, Divine Shield |

### Combat System
- Turn-based battles with rich ASCII animations
- Status effects: Burn, Freeze, Poison, Stun, Blind
- Critical hits, dodge chance, elemental weaknesses/resistances
- Skills with MP costs that unlock as you level up

### World & Story
- **5 explorable zones**: Ashenvale Village, Verdant Forest, Dark Dungeon, Castle Malachar, Crimson Peaks
- **4 major boss battles**: Treant Elder, Lich King, Demon Lord Malachar, Elder Dragon
- **4 story quests** with prerequisites and rich rewards
- **9 NPCs** with contextual dialogue that changes based on world state

### Equipment System
- 5 equipment slots: Weapon, Armor, Helmet, Boots, Accessory
- 43+ unique items across all tiers
- Stats dynamically recalculated on equip/unequip
- Shops in each zone with zone-appropriate gear

### Progression
- Level up with XP gained from battles
- Stats grow per class growth rates
- New skills unlock at levels 3, 6, 10, 15
- Gold economy: earn from battles, spend in shops or inns

### Other
- Save/load system (3 save slots, stored in `~/.ascii_rpg_saves/`)
- Death system: respawn in town with partial HP/MP penalty
- Inn resting: full HP/MP restore for 30 gold

## File Structure

```
rpg/
├── __init__.py     - Package init
├── main.py         - Entry point
├── game.py         - Main game loop, screens, menus
├── colors.py       - ANSI color system
├── ui.py           - Terminal UI rendering
├── character.py    - Player, classes, skills, leveling
├── items.py        - All items and equipment
├── monsters.py     - All monsters with ASCII art
├── combat.py       - Turn-based combat system
├── world.py        - Locations, NPCs, quests
└── save_load.py    - Save/load system
```
