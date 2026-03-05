"""Monsters with full ASCII art and combat AI."""
import random
from dataclasses import dataclass, field
from typing import List, Callable
from .colors import C


@dataclass
class Monster:
    id: str
    name: str
    level: int
    max_hp: int
    attack: int
    defense: int
    speed: int
    intelligence: int
    xp_reward: int
    gold_min: int
    gold_max: int
    color: str
    ascii_art: List[str]
    loot_table: List[tuple]    # [(item_id, chance), ...]
    abilities: List[str]       # ability names
    description: str
    weakness: str = ''         # 'fire','ice','holy','dark' etc.
    resistance: str = ''
    boss: bool = False

    # Runtime state (set when battle starts)
    hp: int = field(default=0, init=False)
    status_effects: dict = field(default_factory=dict, init=False)
    _phoenix_used: bool = field(default=False, init=False)

    def __post_init__(self):
        self.hp = self.max_hp

    def reset(self):
        self.hp = self.max_hp
        self.status_effects = {}
        self._phoenix_used = False

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount, element=''):
        mult = 1.0
        if element and element == self.weakness:
            mult = 1.5
        elif element and element == self.resistance:
            mult = 0.5
        dmg = max(1, int(amount * mult))
        self.hp = max(0, self.hp - dmg)
        return dmg, mult

    def apply_status(self, effect, turns=3):
        self.status_effects[effect] = max(self.status_effects.get(effect, 0), turns)

    def tick_status(self):
        msgs = []
        expired = []
        for eff, turns in list(self.status_effects.items()):
            if eff == 'burn':
                dmg = max(1, int(self.max_hp * 0.06))
                self.hp = max(0, self.hp - dmg)
                msgs.append(f'{C.FIRE}🔥 {self.name} burns for {dmg}!{C.RESET}')
            elif eff == 'poison':
                dmg = max(1, int(self.max_hp * 0.07))
                self.hp = max(0, self.hp - dmg)
                msgs.append(f'{C.POISON}☠ {self.name} is poisoned for {dmg}!{C.RESET}')
            self.status_effects[eff] -= 1
            if self.status_effects[eff] <= 0:
                expired.append(eff)
        for e in expired:
            del self.status_effects[e]
        return msgs

    def choose_action(self, player):
        """Simple AI: pick an ability or basic attack."""
        if random.random() < 0.35 and self.abilities:
            return random.choice(self.abilities)
        return 'attack'

    def gold_drop(self):
        return random.randint(self.gold_min, self.gold_max)

    def loot(self):
        drops = []
        for item_id, chance in self.loot_table:
            if random.random() < chance:
                drops.append(item_id)
        return drops


# ── Monster Definitions ───────────────────────────────────────────────────────

def _make_monsters() -> dict[str, Monster]:
    m = {}

    # ── FOREST ───────────────────────────────────────────────────────────────
    m['slime'] = Monster(
        id='slime', name='Green Slime', level=1,
        max_hp=30, attack=6, defense=2, speed=3, intelligence=1,
        xp_reward=15, gold_min=2, gold_max=8,
        color=C.BGREEN, weakness='fire', resistance='',
        description='A gelatinous creature that oozes along the ground.',
        ascii_art=[
            f'{C.BGREEN}  ╭───╮  ',
            f'{C.BGREEN} ( o o ) ',
            f'{C.BGREEN}  ╰───╯  ',
            f'{C.BGREEN}  ░░░░░  ',
        ],
        loot_table=[('health_potion', 0.3)],
        abilities=['slime_spit'],
    )

    m['wolf'] = Monster(
        id='wolf', name='Forest Wolf', level=2,
        max_hp=55, attack=12, defense=5, speed=14, intelligence=4,
        xp_reward=30, gold_min=5, gold_max=15,
        color=C.SILVER, weakness='fire',
        description='A fierce wolf that hunts in packs.',
        ascii_art=[
            f'{C.SILVER}   /\\  /\\ ',
            f'{C.SILVER}  ( oo )  ',
            f'{C.SILVER} ≡[  ]≡   ',
            f'{C.SILVER}  /  \\   ',
        ],
        loot_table=[('health_potion', 0.2), ('leather_boots', 0.05)],
        abilities=['howl', 'bite'],
    )

    m['goblin'] = Monster(
        id='goblin', name='Goblin Scout', level=2,
        max_hp=45, attack=11, defense=4, speed=12, intelligence=5,
        xp_reward=25, gold_min=8, gold_max=20,
        color=C.BGREEN, weakness='holy',
        description='A cunning little goblin armed with a rusty knife.',
        ascii_art=[
            f'{C.BGREEN}   o/    ',
            f'{C.BGREEN}  /|\\   ',
            f'{C.BGREEN}  / \\   ',
        ],
        loot_table=[('health_potion', 0.25), ('rusty_sword', 0.08), ('iron_ring', 0.05)],
        abilities=['cheap_shot', 'flee'],
    )

    m['giant_spider'] = Monster(
        id='giant_spider', name='Giant Spider', level=3,
        max_hp=70, attack=14, defense=7, speed=10, intelligence=3,
        xp_reward=40, gold_min=5, gold_max=12,
        color=C.BROWN, weakness='fire', resistance='poison',
        description='A massive arachnid with venomous fangs.',
        ascii_art=[
            f'{C.BROWN} /\\  /\\ ',
            f'{C.BROWN}|  ()  |',
            f'{C.BROWN} \\|  |/ ',
            f'{C.BROWN} /|  |\\ ',
        ],
        loot_table=[('health_potion', 0.2), ('mana_potion', 0.1)],
        abilities=['web_shot', 'venom_bite'],
    )

    m['forest_boss'] = Monster(
        id='forest_boss', name='Treant Elder', level=5,
        max_hp=220, attack=20, defense=18, speed=5, intelligence=8,
        xp_reward=180, gold_min=60, gold_max=100,
        color=C.LIME, weakness='fire', resistance='',
        description='An ancient tree-spirit corrupted by dark magic.',
        boss=True,
        ascii_art=[
            f'{C.LIME}  ╔╦╦╦╗  ',
            f'{C.LIME} ╔╣╠╠╣╗  ',
            f'{C.BROWN} ║║║║║║  ',
            f'{C.BROWN}╔╩╩╩╩╩╗  ',
            f'{C.BROWN}╚══════╝  ',
        ],
        loot_table=[('iron_sword', 0.5), ('chain_mail', 0.4), ('health_potion', 0.8)],
        abilities=['root_slam', 'thorn_volley', 'ancient_fury'],
    )

    # ── DUNGEON ───────────────────────────────────────────────────────────────
    m['skeleton'] = Monster(
        id='skeleton', name='Skeleton Warrior', level=4,
        max_hp=80, attack=16, defense=10, speed=8, intelligence=3,
        xp_reward=55, gold_min=10, gold_max=25,
        color=C.WHITE, weakness='holy', resistance='poison',
        description='Animated bones that rattle menacingly.',
        ascii_art=[
            f'{C.WHITE}   ☠    ',
            f'{C.WHITE}  /|\\   ',
            f'{C.WHITE} / | \\ ',
        ],
        loot_table=[('health_potion', 0.2), ('iron_helm', 0.08)],
        abilities=['bone_throw', 'rattle'],
    )

    m['zombie'] = Monster(
        id='zombie', name='Rotting Zombie', level=4,
        max_hp=110, attack=13, defense=14, speed=4, intelligence=1,
        xp_reward=50, gold_min=8, gold_max=18,
        color=C.POISON, weakness='holy', resistance='poison',
        description='A shambling corpse that spreads disease.',
        ascii_art=[
            f'{C.POISON}   Ö    ',
            f'{C.POISON}  /~\\   ',
            f'{C.BROWN}  |_|   ',
            f'{C.BROWN} / | \\ ',
        ],
        loot_table=[('health_potion', 0.15), ('mana_potion', 0.1)],
        abilities=['diseased_bite', 'shamble'],
    )

    m['dark_mage'] = Monster(
        id='dark_mage', name='Dark Mage', level=5,
        max_hp=75, attack=10, defense=8, speed=9, intelligence=22,
        xp_reward=80, gold_min=20, gold_max=45,
        color=C.PURPLE, weakness='holy', resistance='dark',
        description='A rogue wizard corrupted by dark magic.',
        ascii_art=[
            f'{C.PURPLE}  /\\◆/\\ ',
            f'{C.PURPLE}  |ÒÓ|  ',
            f'{C.PURPLE}  ╚═╦╝  ',
            f'{C.PURPLE}  ~~|~~ ',
        ],
        loot_table=[('mana_potion', 0.4), ('crystal_staff', 0.1), ('mage_robe', 0.08)],
        abilities=['dark_bolt', 'shadow_bind', 'drain_life'],
    )

    m['stone_golem'] = Monster(
        id='stone_golem', name='Stone Golem', level=6,
        max_hp=160, attack=22, defense=25, speed=3, intelligence=2,
        xp_reward=110, gold_min=15, gold_max=35,
        color=C.SILVER, weakness='', resistance='fire',
        description='A massive construct of animated stone.',
        ascii_art=[
            f'{C.SILVER} ╔═══╗  ',
            f'{C.SILVER} ║ ■ ║  ',
            f'{C.SILVER}╔╝═══╚╗ ',
            f'{C.SILVER}╚═════╝ ',
            f'{C.SILVER} ║   ║  ',
        ],
        loot_table=[('iron_helm', 0.15), ('plate_armor', 0.06), ('steel_sword', 0.06)],
        abilities=['ground_slam', 'stone_throw'],
    )

    m['dungeon_boss'] = Monster(
        id='dungeon_boss', name='Lich King', level=9,
        max_hp=380, attack=30, defense=20, speed=12, intelligence=35,
        xp_reward=400, gold_min=120, gold_max=200,
        color=C.SHADOW, weakness='holy', resistance='dark',
        description='An undead sorcerer of immense power who commands the dungeon.',
        boss=True,
        ascii_art=[
            f'{C.PURPLE}  ╔═☠═╗  ',
            f'{C.SHADOW}  ║╬║╬║  ',
            f'{C.SHADOW} ╔╩═╪═╩╗ ',
            f'{C.PURPLE} ║~~~~~║ ',
            f'{C.SHADOW} ╚═════╝ ',
        ],
        loot_table=[('silver_sword', 0.4), ('arcane_robe', 0.35), ('large_health', 1.0),
                    ('crown_of_wisdom', 0.15), ('castle_key', 1.0)],
        abilities=['death_coil', 'undead_army', 'soul_drain', 'lich_form'],
    )

    # ── CASTLE ────────────────────────────────────────────────────────────────
    m['knight'] = Monster(
        id='knight', name='Cursed Knight', level=8,
        max_hp=140, attack=28, defense=24, speed=10, intelligence=8,
        xp_reward=120, gold_min=30, gold_max=60,
        color=C.SILVER, weakness='holy', resistance='',
        description='A once noble knight now bound to serve the demon lord.',
        ascii_art=[
            f'{C.SILVER}  ╔═╗   ',
            f'{C.SILVER} ╔╣X╠╗  ',
            f'{C.SILVER} ╠╝═╚╣  ',
            f'{C.SILVER} ║ ║ ║  ',
        ],
        loot_table=[('chain_mail', 0.12), ('steel_sword', 0.10), ('large_health', 0.3)],
        abilities=['heavy_slash', 'shield_wall', 'charge'],
    )

    m['fire_demon'] = Monster(
        id='fire_demon', name='Fire Demon', level=9,
        max_hp=130, attack=32, defense=15, speed=13, intelligence=18,
        xp_reward=150, gold_min=35, gold_max=70,
        color=C.FIRE, weakness='ice', resistance='fire',
        description='A demon wreathed in flames from the netherworld.',
        ascii_art=[
            f'{C.FIRE}  /\\▲/\\  ',
            f'{C.BRED}  |ÒÔ|  ',
            f'{C.FIRE}  )═╪═(  ',
            f'{C.BRED}  |   |  ',
            f'{C.FIRE} /|   |\\ ',
        ],
        loot_table=[('large_health', 0.25), ('berserker_ring', 0.1), ('mana_crystal', 0.1)],
        abilities=['flame_burst', 'inferno', 'fire_breath'],
    )

    m['vampire'] = Monster(
        id='vampire', name='Ancient Vampire', level=10,
        max_hp=160, attack=26, defense=18, speed=16, intelligence=22,
        xp_reward=180, gold_min=40, gold_max=80,
        color=C.DARK_RED, weakness='holy', resistance='dark',
        description='A vampire lord who feasts on the living.',
        ascii_art=[
            f'{C.DARK_RED}  /\\__/\\ ',
            f'{C.DARK_RED}  |V  V|  ',
            f'{C.DARK_RED} /|    |\\ ',
            f'{C.DARK_RED}  \\____/  ',
        ],
        loot_table=[('boots_of_speed', 0.12), ('shadow_cloak', 0.10), ('large_health', 0.4)],
        abilities=['blood_drain', 'hypnotize', 'bat_swarm'],
    )

    m['castle_boss'] = Monster(
        id='castle_boss', name='Demon Lord Malachar', level=14,
        max_hp=600, attack=45, defense=30, speed=14, intelligence=40,
        xp_reward=800, gold_min=250, gold_max=400,
        color=C.DARK_RED, weakness='holy', resistance='dark',
        description='The malevolent ruler of this realm. His very presence warps reality.',
        boss=True,
        ascii_art=[
            f'{C.DARK_RED}   ╔╦╦╦╗   ',
            f'{C.BRED}  ╔╣◆ ◆╠╗  ',
            f'{C.DARK_RED}  ║╠═▼═╣║  ',
            f'{C.BRED} ╔╝╚═════╚╗╗ ',
            f'{C.DARK_RED} ╠═══════════╣ ',
            f'{C.SHADOW} ║▓▓▓▓▓▓▓▓▓║ ',
        ],
        loot_table=[('dragon_slayer', 0.5), ('archmage_staff', 0.5),
                    ('void_blade', 0.3), ('amulet_of_power', 0.6),
                    ('rejuvenation', 1.0), ('ancient_relic', 1.0)],
        abilities=['hellfire', 'demon_crush', 'dark_nova', 'reality_rend', 'enrage'],
    )

    # ── SPECIAL ───────────────────────────────────────────────────────────────
    m['dragon'] = Monster(
        id='dragon', name='Elder Dragon', level=16,
        max_hp=900, attack=55, defense=40, speed=12, intelligence=30,
        xp_reward=1200, gold_min=400, gold_max=600,
        color=C.FIRE, weakness='ice', resistance='fire',
        description='The last of the ancient dragons, a creature of pure destruction.',
        boss=True,
        ascii_art=[
            f'{C.FIRE}       /\\       ',
            f'{C.BRED}  /\\ /XX\\ /\\  ',
            f'{C.FIRE} ( \\|  ██  |/ )',
            f'{C.BRED}  \\  ════  /   ',
            f'{C.FIRE}  ══╩════╩══   ',
        ],
        loot_table=[('dragon_slayer', 0.8), ('dragon_scale', 0.7),
                    ('amulet_of_power', 0.5), ('rejuvenation', 1.0)],
        abilities=['fire_breath', 'wing_blast', 'dragon_roar', 'flame_storm'],
    )

    return m

MONSTERS = _make_monsters()


def get_monster(monster_id: str) -> Monster:
    """Get a fresh copy of a monster."""
    import copy
    m = copy.deepcopy(MONSTERS[monster_id])
    m.reset()
    return m


# ── Encounter tables by zone ──────────────────────────────────────────────────
ENCOUNTERS = {
    'forest': [
        ('slime', 0.35),
        ('wolf', 0.30),
        ('goblin', 0.25),
        ('giant_spider', 0.10),
    ],
    'dungeon': [
        ('skeleton', 0.30),
        ('zombie', 0.25),
        ('dark_mage', 0.25),
        ('stone_golem', 0.20),
    ],
    'castle': [
        ('knight', 0.35),
        ('fire_demon', 0.30),
        ('vampire', 0.25),
        ('dark_mage', 0.10),
    ],
}


def random_encounter(zone: str) -> Monster:
    table = ENCOUNTERS.get(zone, ENCOUNTERS['forest'])
    ids, weights = zip(*table)
    chosen = random.choices(ids, weights=weights)[0]
    return get_monster(chosen)


# ── Monster ability descriptions ──────────────────────────────────────────────
ABILITY_TEXT = {
    'slime_spit':    (f'{C.BGREEN}Slime Spit{C.RESET}',    0.0,  0.8, '', 0),
    'howl':          (f'{C.SILVER}Howl{C.RESET}',          0.0,  0.0, 'fear', 0.3),
    'bite':          (f'{C.SILVER}Savage Bite{C.RESET}',   0.0,  1.4, '', 0),
    'cheap_shot':    (f'{C.BGREEN}Cheap Shot{C.RESET}',    0.0,  1.2, 'stun', 0.25),
    'flee':          (f'{C.BGREEN}Flee!{C.RESET}',         0.0,  0.0, '', 0),
    'web_shot':      (f'{C.BROWN}Web Shot{C.RESET}',       0.0,  0.6, 'slow', 0.5),
    'venom_bite':    (f'{C.POISON}Venom Bite{C.RESET}',    0.0,  1.1, 'poison', 0.7),
    'root_slam':     (f'{C.LIME}Root Slam{C.RESET}',       0.0,  1.6, 'stun', 0.4),
    'thorn_volley':  (f'{C.LIME}Thorn Volley{C.RESET}',    0.0,  0.9, '', 0),
    'ancient_fury':  (f'{C.FIRE}Ancient Fury{C.RESET}',    0.0,  2.2, '', 0),
    'bone_throw':    (f'{C.WHITE}Bone Throw{C.RESET}',     0.0,  1.0, '', 0),
    'rattle':        (f'{C.WHITE}Death Rattle{C.RESET}',   0.0,  0.5, 'fear', 0.2),
    'diseased_bite': (f'{C.POISON}Diseased Bite{C.RESET}', 0.0,  1.1, 'poison', 0.6),
    'shamble':       (f'{C.POISON}Shamble{C.RESET}',       0.0,  0.8, '', 0),
    'dark_bolt':     (f'{C.PURPLE}Dark Bolt{C.RESET}',     0.0,  1.5, '', 0),
    'shadow_bind':   (f'{C.SHADOW}Shadow Bind{C.RESET}',   0.0,  0.4, 'stun', 0.5),
    'drain_life':    (f'{C.PURPLE}Drain Life{C.RESET}',    0.0,  1.3, '', 0),
    'ground_slam':   (f'{C.SILVER}Ground Slam{C.RESET}',   0.0,  1.8, 'stun', 0.35),
    'stone_throw':   (f'{C.SILVER}Stone Throw{C.RESET}',   0.0,  1.3, '', 0),
    'death_coil':    (f'{C.SHADOW}Death Coil{C.RESET}',    0.0,  1.8, 'poison', 0.5),
    'undead_army':   (f'{C.SHADOW}Undead Army{C.RESET}',   0.0,  2.5, '', 0),
    'soul_drain':    (f'{C.PURPLE}Soul Drain{C.RESET}',    0.0,  1.6, 'burn', 0.4),
    'lich_form':     (f'{C.PURPLE}Lich Form{C.RESET}',     0.0,  0.0, '', 0),
    'heavy_slash':   (f'{C.SILVER}Heavy Slash{C.RESET}',   0.0,  1.5, '', 0),
    'shield_wall':   (f'{C.SILVER}Shield Wall{C.RESET}',   0.0,  0.3, '', 0),
    'charge':        (f'{C.SILVER}Charge{C.RESET}',        0.0,  1.7, 'stun', 0.3),
    'flame_burst':   (f'{C.FIRE}Flame Burst{C.RESET}',     0.0,  1.4, 'burn', 0.5),
    'inferno':       (f'{C.FIRE}Inferno{C.RESET}',         0.0,  2.0, 'burn', 0.8),
    'fire_breath':   (f'{C.FIRE}Fire Breath{C.RESET}',     0.0,  1.8, 'burn', 0.6),
    'blood_drain':   (f'{C.DARK_RED}Blood Drain{C.RESET}', 0.0,  1.3, '', 0),
    'hypnotize':     (f'{C.PURPLE}Hypnotize{C.RESET}',     0.0,  0.0, 'stun', 0.5),
    'bat_swarm':     (f'{C.DARK_RED}Bat Swarm{C.RESET}',   0.0,  0.9, 'blind', 0.4),
    'hellfire':      (f'{C.BRED}Hellfire{C.RESET}',        0.0,  2.4, 'burn', 0.7),
    'demon_crush':   (f'{C.BRED}Demon Crush{C.RESET}',     0.0,  2.0, 'stun', 0.4),
    'dark_nova':     (f'{C.PURPLE}Dark Nova{C.RESET}',     0.0,  3.0, '', 0),
    'reality_rend':  (f'{C.SHADOW}Reality Rend{C.RESET}',  0.0,  2.8, 'blind', 0.6),
    'enrage':        (f'{C.BRED}Enrage!{C.RESET}',         0.0,  0.0, '', 0),
    'wing_blast':    (f'{C.FIRE}Wing Blast{C.RESET}',      0.0,  1.5, 'stun', 0.3),
    'dragon_roar':   (f'{C.BRED}Dragon Roar{C.RESET}',     0.0,  0.5, 'fear', 0.5),
    'flame_storm':   (f'{C.FIRE}Flame Storm{C.RESET}',     0.0,  3.5, 'burn', 0.9),
}
