"""World locations, NPCs, quests, and exploration."""
from dataclasses import dataclass, field
from typing import List, Optional, Callable
from .colors import C
from . import ui


# ── Quests ────────────────────────────────────────────────────────────────────

@dataclass
class Quest:
    id: str
    title: str
    description: str
    giver: str
    reward_gold: int
    reward_xp: int
    reward_items: List[str]
    prerequisite_quests: List[str]
    completion_flag: str        # flag set when complete
    required_flag: str = ''    # flag needed to start


QUESTS = {
    'q_forest': Quest(
        id='q_forest',
        title='The Corrupted Forest',
        description=(
            'Strange creatures have been emerging from the Verdant Forest, '
            'threatening the village. The elder asks you to investigate and '
            'defeat the source of corruption — the Treant Elder.'
        ),
        giver='Elder Maren',
        reward_gold=80, reward_xp=200,
        reward_items=['chain_mail'],
        prerequisite_quests=[],
        completion_flag='forest_cleared',
    ),
    'q_dungeon': Quest(
        id='q_dungeon',
        title='Descent into Darkness',
        description=(
            'The adventurers\' guild reports that an ancient dungeon beneath '
            'the mountains has awakened. The Lich King within holds a key to '
            'the Demon Castle. You must venture in and defeat him.'
        ),
        giver='Guild Master Toryn',
        reward_gold=150, reward_xp=500,
        reward_items=['silver_sword'],
        prerequisite_quests=['q_forest'],
        completion_flag='dungeon_cleared',
        required_flag='forest_cleared',
    ),
    'q_castle': Quest(
        id='q_castle',
        title='The Demon Lord\'s Castle',
        description=(
            'With the Castle Key in hand, you must storm the Demon Lord '
            'Malachar\'s stronghold and end his reign of terror once and for all. '
            'The fate of the world rests on your shoulders.'
        ),
        giver='Sage Lyria',
        reward_gold=300, reward_xp=1000,
        reward_items=['amulet_of_power'],
        prerequisite_quests=['q_dungeon'],
        completion_flag='castle_cleared',
        required_flag='dungeon_cleared',
    ),
    'q_dragon': Quest(
        id='q_dragon',
        title='The Elder Dragon',
        description=(
            'An ancient dragon has awakened in the mountains, drawn by the '
            'disturbance of the demon lord\'s defeat. Only the mightiest hero '
            'can face this legendary beast.'
        ),
        giver='Dragon Lore Master',
        reward_gold=500, reward_xp=2000,
        reward_items=['dragon_scale'],
        prerequisite_quests=['q_castle'],
        completion_flag='dragon_slain',
        required_flag='castle_cleared',
    ),
}


# ── NPCs ──────────────────────────────────────────────────────────────────────

@dataclass
class NPC:
    name: str
    color: str
    icon: str
    dialogues: dict      # {flag_state: [lines]}
    quest_id: Optional[str] = None
    shop_id: Optional[str] = None


NPCS = {
    'elder': NPC(
        name='Elder Maren',
        color=C.BWHITE,
        icon='🧙',
        quest_id='q_forest',
        dialogues={
            'default': [
                f'{C.BWHITE}"Welcome, traveller. Our village is in dire need."{C.RESET}',
                f'{C.BWHITE}"Dark creatures stir in the Verdant Forest to the east."{C.RESET}',
                f'{C.BWHITE}"Please — venture there and put an end to this corruption."{C.RESET}',
            ],
            'forest_cleared': [
                f'{C.BWHITE}"You have done it! The forest is at peace once more."{C.RESET}',
                f'{C.BWHITE}"But I fear this was only the beginning of something darker..."{C.RESET}',
            ],
        }
    ),
    'blacksmith': NPC(
        name='Gareth the Smith',
        color=C.ORANGE,
        icon='⚒',
        shop_id='town',
        dialogues={
            'default': [
                f'{C.ORANGE}"Fine weapons and armor, straight from the forge!"{C.RESET}',
                f'{C.ORANGE}"Buy something or stop blockin\' me light!"{C.RESET}',
            ],
        }
    ),
    'guild_master': NPC(
        name='Guild Master Toryn',
        color=C.BCYAN,
        icon='📜',
        quest_id='q_dungeon',
        dialogues={
            'default': [
                f'{C.BCYAN}"Ah, a capable adventurer! We have a dire situation."{C.RESET}',
                f'{C.BCYAN}"An ancient dungeon beneath the mountains has stirred to life."{C.RESET}',
            ],
            'forest_cleared': [
                f'{C.BCYAN}"You cleared the forest? Impressive. Now we need your help again."{C.RESET}',
                f'{C.BCYAN}"The dungeon holds answers — and a key to the demon castle."{C.RESET}',
            ],
            'dungeon_cleared': [
                f'{C.BCYAN}"The Lich King is defeated! You are a true hero."{C.RESET}',
                f'{C.BCYAN}"The Castle Key... use it well."{C.RESET}',
            ],
        }
    ),
    'innkeeper': NPC(
        name='Meg the Innkeeper',
        color=C.BGREEN,
        icon='🏠',
        dialogues={
            'default': [
                f'{C.BGREEN}"A warm bed and hot meal for {C.GOLD}30 gold{C.BGREEN}!"{C.RESET}',
                f'{C.BGREEN}"You look like you\'ve been through the wringer, dearie."{C.RESET}',
            ],
        }
    ),
    'sage': NPC(
        name='Sage Lyria',
        color=C.PURPLE,
        icon='🔮',
        quest_id='q_castle',
        dialogues={
            'default': [
                f'{C.PURPLE}"The threads of fate weave dark patterns, hero."{C.RESET}',
                f'{C.PURPLE}"I sense great power in you — and great peril ahead."{C.RESET}',
            ],
            'dungeon_cleared': [
                f'{C.PURPLE}"The Lich King falls... but the Demon Lord grows stronger."{C.RESET}',
                f'{C.PURPLE}"You must storm Castle Malachar. The world depends on it."{C.RESET}',
            ],
            'castle_cleared': [
                f'{C.PURPLE}"The Demon Lord is vanquished! But an elder dragon stirs..."{C.RESET}',
                f'{C.PURPLE}"Your destiny is not yet complete, mighty one."{C.RESET}',
            ],
        }
    ),
    'camp_merchant': NPC(
        name='Wandering Merchant',
        color=C.GOLD,
        icon='🛒',
        shop_id='forest_camp',
        dialogues={
            'default': [
                f'{C.GOLD}"Psst! Finest wares this side of the dungeon!"{C.RESET}',
                f'{C.GOLD}"I\'ve got gear that\'ll keep you alive in those woods."{C.RESET}',
            ],
        }
    ),
    'dungeon_merchant': NPC(
        name='Rogue Trader',
        color=C.SHADOW,
        icon='💀',
        shop_id='dungeon',
        dialogues={
            'default': [
                f'{C.SHADOW}"How are you still alive down here?"{C.RESET}',
                f'{C.SHADOW}"...Doesn\'t matter. Want to buy something?"{C.RESET}',
            ],
        }
    ),
    'castle_merchant': NPC(
        name='Castle Armorer',
        color=C.BRED,
        icon='⚔',
        shop_id='castle',
        dialogues={
            'default': [
                f'{C.BRED}"Only the strongest gear for the final battle!"{C.RESET}',
            ],
        }
    ),
    'dragon_lore': NPC(
        name='Dragon Lore Master',
        color=C.FIRE,
        icon='🐉',
        quest_id='q_dragon',
        dialogues={
            'default': [
                f'{C.FIRE}"You feel the heat? That\'s the Elder Dragon\'s breath."{C.RESET}',
            ],
            'castle_cleared': [
                f'{C.FIRE}"The Elder Dragon has awakened in the Crimson Peaks!"{C.RESET}',
                f'{C.FIRE}"No mortal has faced it and lived... Will you try?"{C.RESET}',
            ],
            'dragon_slain': [
                f'{C.FIRE}"Incredible! You slew the Elder Dragon! You are a legend!"{C.RESET}',
            ],
        }
    ),
}


# ── Locations ─────────────────────────────────────────────────────────────────

@dataclass
class Location:
    id: str
    name: str
    color: str
    short_desc: str
    long_desc: str
    ascii_art: List[str]
    connections: List[str]      # location IDs you can travel to
    npcs: List[str]             # NPC IDs present
    encounters: Optional[str]   # encounter zone, or None
    boss_id: Optional[str]      # boss monster ID
    boss_flag: str              # flag set when boss beaten
    required_flag: str = ''    # flag needed to enter
    shop_id: Optional[str] = None
    rest_available: bool = False


LOCATIONS: dict[str, Location] = {

    'town': Location(
        id='town', name='Ashenvale Village', color=C.BGREEN,
        short_desc='A quiet village, your starting point.',
        long_desc=(
            'The small village of Ashenvale sits at the edge of the Verdant Forest. '
            'Its cobblestone streets and warm hearths offer refuge from the dangers beyond.'
        ),
        ascii_art=[
            f'{C.BGREEN}  🌲  {C.BYELLOW}🏠🏠🏠{C.BGREEN}  🌲  ',
            f'{C.BGREEN} 🌲🌲 {C.BYELLOW}🏚 🏛 🏚{C.BGREEN} 🌲🌲',
            f'{C.BGREEN}🌲🌲🌲{C.BROWN}══════════{C.BGREEN}🌲🌲🌲',
            f'{C.BROWN}        ASHENVALE        ',
        ],
        connections=['forest', 'mountain_pass'],
        npcs=['elder', 'blacksmith', 'innkeeper', 'sage'],
        encounters=None,
        boss_id=None, boss_flag='',
        rest_available=True,
    ),

    'forest': Location(
        id='forest', name='Verdant Forest', color=C.LIME,
        short_desc='A dense, corrupted forest full of dangers.',
        long_desc=(
            'The once peaceful Verdant Forest has fallen to dark corruption. '
            'Strange creatures roam its shadowy paths, and the trees themselves '
            'seem to writhe and groan.'
        ),
        ascii_art=[
            f'{C.BGREEN}🌲🌲🌲🌲🌲🌲🌲🌲🌲🌲',
            f'{C.LIME} 🌿  🍄  🌿  🦋 🌿',
            f'{C.BROWN}  ┄┄┄┄┄PATH┄┄┄┄┄  ',
            f'{C.BGREEN}🌲🌲🌲🌲🌲🌲🌲🌲🌲🌲',
        ],
        connections=['town', 'forest_camp'],
        npcs=['camp_merchant'],
        encounters='forest',
        boss_id='forest_boss', boss_flag='forest_cleared',
        rest_available=False,
    ),

    'forest_camp': Location(
        id='forest_camp', name='Adventurer\'s Camp', color=C.ORANGE,
        short_desc='A hidden camp deep in the forest.',
        long_desc=(
            'A small clearing where weary adventurers rest. '
            'A crackling fire offers warmth, and a merchant has set up shop.'
        ),
        ascii_art=[
            f'{C.ORANGE}  🌲     🌲  ',
            f'{C.BYELLOW}    🔥     ',
            f'{C.BROWN}  ⛺  ⛺  ',
            f'{C.ORANGE} 🌲  Camp  🌲',
        ],
        connections=['forest'],
        npcs=['camp_merchant'],
        encounters='forest',
        boss_id=None, boss_flag='',
        rest_available=True,
        required_flag='',
    ),

    'mountain_pass': Location(
        id='mountain_pass', name='Mountain Pass', color=C.SILVER,
        short_desc='A perilous pass through the mountains.',
        long_desc=(
            'The narrow mountain pass winds between jagged peaks. '
            'The dungeon entrance lies ahead, carved into the living rock.'
        ),
        ascii_art=[
            f'{C.SILVER} /\\  /\\  /\\  ',
            f'{C.SHADOW}/  \\/  \\/  \\',
            f'{C.BROWN}  ┄PATH┄    ',
            f'{C.SHADOW}[DUNGEON →] ',
        ],
        connections=['town', 'dungeon'],
        npcs=[],
        encounters=None,
        boss_id=None, boss_flag='',
        required_flag='forest_cleared',
    ),

    'dungeon': Location(
        id='dungeon', name='Dark Dungeon', color=C.SHADOW,
        short_desc='An ancient dungeon teeming with undead.',
        long_desc=(
            'The dungeon reeks of death and decay. Torches flicker on damp walls. '
            'The screams of the undead echo through endless corridors. '
            'Somewhere below, the Lich King waits.'
        ),
        ascii_art=[
            f'{C.SHADOW}▓▓▓▓▓▓▓▓▓▓▓▓',
            f'{C.SHADOW}▓ {C.BYELLOW}[DUNGEON]{C.SHADOW} ▓',
            f'{C.SHADOW}▓ {C.WHITE}☠  ☠  ☠{C.SHADOW} ▓',
            f'{C.SHADOW}▓▓▓▓▓▓▓▓▓▓▓▓',
        ],
        connections=['mountain_pass'],
        npcs=['dungeon_merchant'],
        encounters='dungeon',
        boss_id='dungeon_boss', boss_flag='dungeon_cleared',
        required_flag='forest_cleared',
        shop_id='dungeon',
    ),

    'castle_approach': Location(
        id='castle_approach', name='Castle Approach', color=C.DARK_RED,
        short_desc='The blasted wasteland before the Demon Castle.',
        long_desc=(
            'A desolate landscape of scorched earth and ash. '
            'The Demon Castle looms on the horizon, its spires piercing black storm clouds.'
        ),
        ascii_art=[
            f'{C.DARK_RED}  🏰🏰🏰  ',
            f'{C.BRED} ╔═══════╗ ',
            f'{C.SHADOW} ░░░░░░░░░ ',
            f'{C.BROWN} ─── Path ─',
        ],
        connections=['town', 'castle'],
        npcs=['sage', 'castle_merchant', 'dragon_lore'],
        encounters=None,
        boss_id=None, boss_flag='',
        required_flag='dungeon_cleared',
    ),

    'castle': Location(
        id='castle', name='Castle Malachar', color=C.BRED,
        short_desc='The terrifying seat of the Demon Lord.',
        long_desc=(
            'The Demon Lord\'s castle is a monument to darkness and despair. '
            'Cursed knights patrol its halls. Fire demons guard every chamber. '
            'At the top of the highest tower waits Malachar himself.'
        ),
        ascii_art=[
            f'{C.BRED}  ║ ║ ║ ║  ',
            f'{C.DARK_RED} ╔╩═╩═╩═╩╗',
            f'{C.BRED} ║🔥CASTLE🔥║',
            f'{C.DARK_RED} ╚═════════╝',
        ],
        connections=['castle_approach'],
        npcs=['castle_merchant'],
        encounters='castle',
        boss_id='castle_boss', boss_flag='castle_cleared',
        required_flag='dungeon_cleared',
        shop_id='castle',
    ),

    'crimson_peaks': Location(
        id='crimson_peaks', name='Crimson Peaks', color=C.FIRE,
        short_desc='The volcanic lair of the Elder Dragon.',
        long_desc=(
            'Towering volcanic peaks belch smoke and lava. '
            'The heat is intense — the Elder Dragon makes its home in the caldera above. '
            'This is the ultimate test of any hero.'
        ),
        ascii_art=[
            f'{C.FIRE} /\\ 🌋 /\\ ',
            f'{C.BRED}/  \\   /  \\',
            f'{C.ORANGE}  🔥 🔥 🔥  ',
            f'{C.FIRE}  DRAGON LAIR',
        ],
        connections=['castle_approach'],
        npcs=['dragon_lore'],
        encounters=None,
        boss_id='dragon', boss_flag='dragon_slain',
        required_flag='castle_cleared',
    ),
}


def get_npc_dialogue(npc: NPC, flags: dict) -> List[str]:
    """Get contextual dialogue based on world state."""
    for flag_key in reversed(list(npc.dialogues.keys())):
        if flag_key == 'default':
            continue
        if flags.get(flag_key, False):
            return npc.dialogues[flag_key]
    return npc.dialogues.get('default', [f'"{npc.name} has nothing to say."'])


def can_enter(location: Location, flags: dict) -> bool:
    if not location.required_flag:
        return True
    return flags.get(location.required_flag, False)


def describe_location(loc: Location):
    """Print a rich location description."""
    ui.clear()
    print()
    print(ui.center_text(f'{loc.color}{C.BOLD}◆ {loc.name} ◆{C.RESET}', 60))
    print()
    for line in loc.ascii_art:
        print(ui.center_text(line, 60))
    print()
    print(ui.center_text(f'{C.SILVER}{loc.long_desc}{C.RESET}', 60))
    print()
