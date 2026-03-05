"""Character classes, stats, and player system."""
import random
from dataclasses import dataclass, field
from typing import List, Optional
from .colors import C, colorize


# ── Character Classes ─────────────────────────────────────────────────────────

@dataclass
class CharClass:
    name: str
    color: str
    description: str
    icon: str
    base_hp: int
    base_mp: int
    base_atk: int
    base_def: int
    base_spd: int
    base_int: int
    base_lck: int
    hp_growth: float
    mp_growth: float
    atk_growth: float
    def_growth: float
    ascii_art: List[str]
    skills: List[str]  # skill IDs unlocked by level


WARRIOR = CharClass(
    name='Warrior', color=C.BRED, icon='⚔',
    description='A powerful melee fighter with unmatched endurance.',
    base_hp=120, base_mp=30, base_atk=18, base_def=15,
    base_spd=10, base_int=6, base_lck=8,
    hp_growth=1.20, mp_growth=1.05, atk_growth=1.15, def_growth=1.18,
    ascii_art=[
        f'{C.SILVER}    o    ',
        f'{C.SILVER}   /|\\   ',
        f'{C.BRED}  ╔═╪═╗  ',
        f'{C.BRED}  ║ │ ║  ',
        f'{C.SILVER}   /|\\   ',
        f'{C.SILVER}  / | \\ ',
    ],
    skills=['power_strike', 'shield_bash', 'battle_cry', 'berserker_rage'],
)

MAGE = CharClass(
    name='Mage', color=C.BCYAN, icon='✦',
    description='A master of arcane arts. Fragile but devastatingly powerful.',
    base_hp=60, base_mp=120, base_atk=8, base_def=6,
    base_spd=9, base_int=20, base_lck=10,
    hp_growth=1.08, mp_growth=1.25, atk_growth=1.05, def_growth=1.05,
    ascii_art=[
        f'{C.PURPLE}    *    ',
        f'{C.BCYAN}   /|\\   ',
        f'{C.PURPLE}  ~~|~~  ',
        f'{C.BCYAN}  ( | )  ',
        f'{C.BCYAN}   /|\\   ',
        f'{C.PURPLE}  /_|_\\ ',
    ],
    skills=['fireball', 'ice_shard', 'thunder_bolt', 'arcane_nova'],
)

ROGUE = CharClass(
    name='Rogue', color=C.BGREEN, icon='✦',
    description='A cunning thief who strikes from the shadows with deadly precision.',
    base_hp=80, base_mp=60, base_atk=14, base_def=9,
    base_spd=18, base_int=10, base_lck=16,
    hp_growth=1.12, mp_growth=1.10, atk_growth=1.14, def_growth=1.08,
    ascii_art=[
        f'{C.SHADOW}    o    ',
        f'{C.BGREEN}   /|\\   ',
        f'{C.SHADOW}  -[|]-  ',
        f'{C.BGREEN}  ( | )  ',
        f'{C.BGREEN}   /|\\   ',
        f'{C.BGREEN}  /_|_\\ ',
    ],
    skills=['backstab', 'poison_blade', 'shadow_step', 'death_mark'],
)

PALADIN = CharClass(
    name='Paladin', color=C.GOLD, icon='✙',
    description='A holy knight who blends faith and steel to protect the weak.',
    base_hp=100, base_mp=70, base_atk=15, base_def=18,
    base_spd=8, base_int=12, base_lck=12,
    hp_growth=1.18, mp_growth=1.12, atk_growth=1.12, def_growth=1.20,
    ascii_art=[
        f'{C.GOLD}    ✙    ',
        f'{C.GOLD}   /|\\   ',
        f'{C.YELLOW} ╔══╪══╗ ',
        f'{C.GOLD}  ║ ✙ ║  ',
        f'{C.YELLOW}   /|\\   ',
        f'{C.GOLD}  /_|_\\ ',
    ],
    skills=['holy_strike', 'divine_shield', 'smite', 'resurrection'],
)

ALL_CLASSES = [WARRIOR, MAGE, ROGUE, PALADIN]


# ── Skills ────────────────────────────────────────────────────────────────────

@dataclass
class Skill:
    id: str
    name: str
    description: str
    mp_cost: int
    damage_mult: float        # multiplier on attack stat (0 = healer/utility)
    magic_mult: float         # multiplier on intelligence
    heal_mult: float          # fraction of max HP healed
    status_effect: str        # 'burn','freeze','poison','stun','blind' or ''
    status_chance: float      # 0-1
    aoe: bool                 # hits all enemies
    color: str
    icon: str

    def usable(self, mp):
        return mp >= self.mp_cost


SKILLS: dict[str, Skill] = {
    # Warrior
    'power_strike': Skill('power_strike','Power Strike','A crushing blow that deals 180% ATK.',
        5, 1.80, 0, 0, '', 0, False, C.BRED, '⚔'),
    'shield_bash': Skill('shield_bash','Shield Bash','Bash with shield, chance to stun.',
        8, 1.20, 0, 0, 'stun', 0.45, False, C.SILVER, '🛡'),
    'battle_cry': Skill('battle_cry','Battle Cry','Heals 20% HP and boosts morale.',
        12, 0, 0, 0.20, '', 0, False, C.YELLOW, '📯'),
    'berserker_rage': Skill('berserker_rage','Berserker Rage','Devastating strike at 280% ATK. Self-damages 10%.',
        15, 2.80, 0, -0.10, '', 0, False, C.FIRE, '💢'),
    # Mage
    'fireball': Skill('fireball','Fireball','A blazing orb. 200% INT damage, burn chance.',
        20, 0, 2.00, 0, 'burn', 0.35, False, C.FIRE, '🔥'),
    'ice_shard': Skill('ice_shard','Ice Shard','Freezing shards. 160% INT, freeze chance.',
        14, 0, 1.60, 0, 'freeze', 0.40, False, C.ICE, '❄'),
    'thunder_bolt': Skill('thunder_bolt','Thunder Bolt','Lightning strike. 240% INT damage.',
        25, 0, 2.40, 0, '', 0, False, C.BYELLOW, '⚡'),
    'arcane_nova': Skill('arcane_nova','Arcane Nova','Massive AoE blast. 180% INT to ALL enemies.',
        35, 0, 1.80, 0, '', 0, True, C.PURPLE, '✨'),
    # Rogue
    'backstab': Skill('backstab','Backstab','Strike vital points. 220% ATK, ignores some DEF.',
        10, 2.20, 0, 0, '', 0, False, C.SHADOW, '🗡'),
    'poison_blade': Skill('poison_blade','Poison Blade','Coat blade with poison. 140% ATK + poison.',
        12, 1.40, 0, 0, 'poison', 0.75, False, C.POISON, '☠'),
    'shadow_step': Skill('shadow_step','Shadow Step','Vanish and reappear. 180% ATK, +50% dodge next turn.',
        18, 1.80, 0, 0, '', 0, False, C.SHADOW, '👤'),
    'death_mark': Skill('death_mark','Death Mark','Mark an enemy. 300% ATK, blind chance.',
        25, 3.00, 0, 0, 'blind', 0.50, False, C.DARK_RED, '💀'),
    # Paladin
    'holy_strike': Skill('holy_strike','Holy Strike','A radiant blow. 150% ATK + 60% INT.',
        10, 1.50, 0.60, 0, '', 0, False, C.GOLD, '✙'),
    'divine_shield': Skill('divine_shield','Divine Shield','Restore 35% HP with holy light.',
        20, 0, 0, 0.35, '', 0, False, C.BYELLOW, '🛡'),
    'smite': Skill('smite','Smite','Call divine wrath. 240% INT damage.',
        28, 0, 2.40, 0, 'stun', 0.25, False, C.BYELLOW, '⚡'),
    'resurrection': Skill('resurrection','Lay on Hands','Touch heals 60% max HP.',
        40, 0, 0, 0.60, '', 0, False, C.GOLD, '✙'),
    # Basic
    'basic_attack': Skill('basic_attack','Attack','A basic attack.',
        0, 1.0, 0, 0, '', 0, False, C.WHITE, '⚔'),
}


# ── Equipment Slots ───────────────────────────────────────────────────────────

SLOTS = ['weapon', 'armor', 'helmet', 'boots', 'accessory']


# ── Player ────────────────────────────────────────────────────────────────────

class Player:
    def __init__(self, name: str, char_class: CharClass):
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.xp = 0
        self.xp_to_level = 100
        self.gold = 50

        # Base stats
        self.max_hp = char_class.base_hp
        self.hp     = self.max_hp
        self.max_mp = char_class.base_mp
        self.mp     = self.max_mp
        self.attack      = char_class.base_atk
        self.defense     = char_class.base_def
        self.speed       = char_class.base_spd
        self.intelligence= char_class.base_int
        self.luck        = char_class.base_lck

        # Equipment
        self.equipment: dict[str, Optional[object]] = {s: None for s in SLOTS}

        # Inventory & skills
        self.inventory: list = []
        self.skills: list[str] = [char_class.skills[0]] if char_class.skills else []
        self.status_effects: dict[str, int] = {}  # effect -> turns remaining
        self.dodge_chance: float = 0.0

        # Flags
        self.quests_completed: list[str] = []
        self.flags: dict[str, bool] = {}

        # Location
        self.location = 'town'

        # Combat stats (derived)
        self._recalc_stats()

    # ── Derived stats ──────────────────────────────────────────────────────

    def _recalc_stats(self):
        """Recalculate stats from base + equipment bonuses."""
        c = self.char_class
        lvl = self.level

        base_max_hp = int(c.base_hp * (c.hp_growth ** (lvl - 1)))
        base_max_mp = int(c.base_mp * (c.mp_growth ** (lvl - 1)))
        base_atk = int(c.base_atk * (c.atk_growth ** (lvl - 1)))
        base_def = int(c.base_def * (c.def_growth ** (lvl - 1)))

        eq_hp = eq_mp = eq_atk = eq_def = eq_spd = eq_int = eq_lck = 0
        for item in self.equipment.values():
            if item:
                eq_hp  += getattr(item, 'bonus_hp', 0)
                eq_mp  += getattr(item, 'bonus_mp', 0)
                eq_atk += getattr(item, 'bonus_atk', 0)
                eq_def += getattr(item, 'bonus_def', 0)
                eq_spd += getattr(item, 'bonus_spd', 0)
                eq_int += getattr(item, 'bonus_int', 0)
                eq_lck += getattr(item, 'bonus_lck', 0)

        self.max_hp = base_max_hp + eq_hp
        self.max_mp = base_max_mp + eq_mp
        self.attack       = base_atk + eq_atk
        self.defense      = base_def + eq_def
        self.speed        = c.base_spd + eq_spd + (lvl - 1)
        self.intelligence = c.base_int + eq_int + (lvl - 1) * 2
        self.luck         = c.base_lck + eq_lck + lvl

    def equip(self, item):
        old = self.equipment.get(item.slot)
        self.equipment[item.slot] = item
        self._recalc_stats()
        # Keep HP/MP within new max
        self.hp = min(self.hp, self.max_hp)
        self.mp = min(self.mp, self.max_mp)
        return old

    def unequip(self, slot):
        old = self.equipment.get(slot)
        self.equipment[slot] = None
        self._recalc_stats()
        return old

    # ── Computed combat values ──────────────────────────────────────────────

    @property
    def total_attack(self):
        return self.attack

    @property
    def total_defense(self):
        return self.defense

    @property
    def crit_chance(self):
        return min(0.5, 0.05 + self.luck * 0.01)

    # ── XP & Leveling ──────────────────────────────────────────────────────

    def gain_xp(self, amount) -> list[str]:
        """Award XP; returns list of level-up messages."""
        messages = []
        self.xp += amount
        while self.xp >= self.xp_to_level:
            self.xp -= self.xp_to_level
            messages += self._level_up()
        return messages

    def _level_up(self) -> list[str]:
        self.level += 1
        old_max_hp = self.max_hp
        old_max_mp = self.max_mp
        self._recalc_stats()
        self.hp = min(self.max_hp, self.hp + (self.max_hp - old_max_hp))
        self.mp = min(self.max_mp, self.mp + (self.max_mp - old_max_mp))
        self.xp_to_level = int(self.xp_to_level * 1.35)

        msgs = [
            f'{C.GOLD}★ LEVEL UP! ★{C.RESET} You are now {C.BYELLOW}Level {self.level}{C.RESET}!',
            f'  HP: {C.BGREEN}+{self.max_hp - old_max_hp}{C.RESET}  '
            f'MP: {C.BCYAN}+{self.max_mp - old_max_mp}{C.RESET}',
        ]

        # Unlock skills
        skill_ids = self.char_class.skills
        unlock_at = [3, 6, 10, 15]
        for threshold, skill_id in zip(unlock_at, skill_ids[1:]):
            if self.level == threshold and skill_id not in self.skills:
                self.skills.append(skill_id)
                skill_name = SKILLS[skill_id].name
                msgs.append(f'  {C.PURPLE}✦ New skill unlocked: {C.BMAGENTA}{skill_name}{C.RESET}!')
        return msgs

    # ── Status Effects ─────────────────────────────────────────────────────

    def apply_status(self, effect: str, turns: int = 3):
        self.status_effects[effect] = max(self.status_effects.get(effect, 0), turns)

    def tick_status(self) -> list[str]:
        """Process status effects at start of turn. Returns damage messages."""
        msgs = []
        expired = []
        for eff, turns in list(self.status_effects.items()):
            if eff == 'burn':
                dmg = max(1, int(self.max_hp * 0.06))
                self.hp = max(0, self.hp - dmg)
                msgs.append(f'{C.FIRE}🔥 Burns for {dmg} damage!{C.RESET}')
            elif eff == 'poison':
                dmg = max(1, int(self.max_hp * 0.08))
                self.hp = max(0, self.hp - dmg)
                msgs.append(f'{C.POISON}☠ Poison deals {dmg} damage!{C.RESET}')
            self.status_effects[eff] -= 1
            if self.status_effects[eff] <= 0:
                expired.append(eff)
                msgs.append(f'{C.SILVER}  {eff.capitalize()} wore off.{C.RESET}')
        for eff in expired:
            del self.status_effects[eff]
        return msgs

    def is_stunned(self):
        return 'stun' in self.status_effects and self.status_effects['stun'] > 0

    def is_frozen(self):
        return 'freeze' in self.status_effects and self.status_effects['freeze'] > 0

    # ── Healing ────────────────────────────────────────────────────────────

    def heal(self, amount):
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def restore_mp(self, amount):
        old = self.mp
        self.mp = min(self.max_mp, self.mp + amount)
        return self.mp - old

    def rest(self):
        """Full rest: restore HP/MP."""
        self.hp = self.max_hp
        self.mp = self.max_mp
        self.status_effects.clear()

    # ── Serialization ──────────────────────────────────────────────────────

    def to_dict(self):
        return {
            'name': self.name,
            'class': self.char_class.name,
            'level': self.level,
            'xp': self.xp,
            'xp_to_level': self.xp_to_level,
            'gold': self.gold,
            'hp': self.hp,
            'mp': self.mp,
            'skills': self.skills,
            'inventory': [i.id for i in self.inventory],
            'equipment': {slot: (item.id if item else None)
                          for slot, item in self.equipment.items()},
            'quests_completed': self.quests_completed,
            'flags': self.flags,
            'location': self.location,
        }

    @classmethod
    def from_dict(cls, data, item_registry):
        from .items import get_item
        cls_map = {c.name: c for c in ALL_CLASSES}
        char_class = cls_map[data['class']]
        p = cls(data['name'], char_class)
        p.level = data['level']
        p.xp = data['xp']
        p.xp_to_level = data['xp_to_level']
        p.gold = data['gold']
        p.skills = data['skills']
        p.quests_completed = data.get('quests_completed', [])
        p.flags = data.get('flags', {})
        p.location = data.get('location', 'town')
        p.inventory = [get_item(iid) for iid in data.get('inventory', []) if iid]
        for slot, iid in data.get('equipment', {}).items():
            if iid:
                p.equipment[slot] = get_item(iid)
        p._recalc_stats()
        p.hp = min(data['hp'], p.max_hp)
        p.mp = min(data['mp'], p.max_mp)
        return p
