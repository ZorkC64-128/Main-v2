"""Items, equipment, and consumables."""
from dataclasses import dataclass, field
from typing import Optional
from .colors import C


@dataclass
class Item:
    id: str
    name: str
    description: str
    item_type: str    # 'weapon','armor','helmet','boots','accessory','potion','key'
    slot: Optional[str]  # equipment slot or None
    value: int        # gold cost
    color: str
    icon: str

    # Stat bonuses (for equipment)
    bonus_hp: int = 0
    bonus_mp: int = 0
    bonus_atk: int = 0
    bonus_def: int = 0
    bonus_spd: int = 0
    bonus_int: int = 0
    bonus_lck: int = 0

    # Potion effect
    heal_hp: int = 0
    heal_mp: int = 0
    revive: bool = False

    def stats_line(self):
        parts = []
        for stat, attr in [('HP', 'bonus_hp'), ('MP', 'bonus_mp'),
                            ('ATK', 'bonus_atk'), ('DEF', 'bonus_def'),
                            ('SPD', 'bonus_spd'), ('INT', 'bonus_int'),
                            ('LCK', 'bonus_lck')]:
            val = getattr(self, attr, 0)
            if val != 0:
                c = C.BGREEN if val > 0 else C.BRED
                sign = '+' if val > 0 else ''
                parts.append(f'{c}{sign}{val} {stat}{C.RESET}')
        if self.heal_hp:
            parts.append(f'{C.BGREEN}Heals {self.heal_hp} HP{C.RESET}')
        if self.heal_mp:
            parts.append(f'{C.BCYAN}Restores {self.heal_mp} MP{C.RESET}')
        return '  '.join(parts) if parts else f'{C.SILVER}No stat bonuses{C.RESET}'

    def display(self):
        return f'{self.color}{self.icon} {self.name}{C.RESET}'


# ── Item Registry ─────────────────────────────────────────────────────────────

_ITEMS: dict[str, Item] = {}

def _reg(*items):
    for i in items:
        _ITEMS[i.id] = i


# ── Weapons ──────────────────────────────────────────────────────────────────
_reg(
    Item('rusty_sword','Rusty Sword','An old blade, better than nothing.',
         'weapon','weapon', 20, C.SILVER,'⚔', bonus_atk=4),
    Item('iron_sword','Iron Sword','A reliable soldier\'s sword.',
         'weapon','weapon', 80, C.WHITE,'⚔', bonus_atk=10),
    Item('steel_sword','Steel Sword','A well-crafted steel blade.',
         'weapon','weapon', 200, C.BCYAN,'⚔', bonus_atk=18),
    Item('silver_sword','Silver Sword','Forged with silver. Effective vs undead.',
         'weapon','weapon', 400, C.SILVER,'⚔', bonus_atk=26, bonus_lck=5),
    Item('dragon_slayer','Dragon Slayer','A legendary greatsword.',
         'weapon','weapon', 1200, C.GOLD,'⚔', bonus_atk=42, bonus_hp=30, bonus_def=5),

    Item('oak_staff','Oak Staff','A gnarled wooden staff.',
         'weapon','weapon', 60, C.BROWN,'✦', bonus_int=8, bonus_mp=20),
    Item('crystal_staff','Crystal Staff','Channels arcane power.',
         'weapon','weapon', 220, C.BCYAN,'✦', bonus_int=18, bonus_mp=40),
    Item('archmage_staff','Archmage Staff','The staff of a legendary mage.',
         'weapon','weapon', 900, C.PURPLE,'✦', bonus_int=32, bonus_mp=80, bonus_spd=3),

    Item('dagger','Dagger','A swift, light blade.',
         'weapon','weapon', 50, C.BGREEN,'🗡', bonus_atk=6, bonus_spd=4),
    Item('shadow_dagger','Shadow Dagger','Vibrates with dark energy.',
         'weapon','weapon', 300, C.SHADOW,'🗡', bonus_atk=20, bonus_spd=8, bonus_lck=6),
    Item('void_blade','Void Blade','A blade that cuts reality itself.',
         'weapon','weapon', 1000, C.PURPLE,'🗡', bonus_atk=35, bonus_spd=10, bonus_int=8),

    Item('holy_sword','Holy Sword','Radiates divine light.',
         'weapon','weapon', 500, C.GOLD,'✙', bonus_atk=22, bonus_def=8, bonus_int=12, bonus_hp=20),
)

# ── Armor ─────────────────────────────────────────────────────────────────────
_reg(
    Item('leather_armor','Leather Armor','Basic hide protection.',
         'armor','armor', 40, C.BROWN,'🛡', bonus_def=5, bonus_hp=10),
    Item('chain_mail','Chain Mail','Interlocked steel rings.',
         'armor','armor', 150, C.SILVER,'🛡', bonus_def=12, bonus_hp=20),
    Item('plate_armor','Plate Armor','Heavy steel plate.',
         'armor','armor', 400, C.BCYAN,'🛡', bonus_def=22, bonus_hp=35, bonus_spd=-2),
    Item('dragon_scale','Dragon Scale Armor','Scales of an ancient dragon.',
         'armor','armor', 1100, C.FIRE,'🛡', bonus_def=35, bonus_hp=60, bonus_int=5),
    Item('mage_robe','Mage Robe','Enchanted with arcane sigils.',
         'armor','armor', 120, C.PURPLE,'👘', bonus_mp=30, bonus_int=6, bonus_def=3),
    Item('arcane_robe','Arcane Robe','Shimmers with stored spells.',
         'armor','armor', 350, C.BCYAN,'👘', bonus_mp=70, bonus_int=14, bonus_def=6),
    Item('shadow_cloak','Shadow Cloak','Wraps you in darkness.',
         'armor','armor', 280, C.SHADOW,'🧥', bonus_def=10, bonus_spd=6, bonus_lck=8),
)

# ── Helmets ───────────────────────────────────────────────────────────────────
_reg(
    Item('iron_helm','Iron Helm','Basic iron headgear.',
         'helmet','helmet', 60, C.SILVER,'⛑', bonus_def=6, bonus_hp=8),
    Item('steel_helm','Steel Helm','Sturdy protection.',
         'helmet','helmet', 180, C.BCYAN,'⛑', bonus_def=12, bonus_hp=15),
    Item('crown_of_wisdom','Crown of Wisdom','A jeweled crown of kings.',
         'helmet','helmet', 800, C.GOLD,'👑', bonus_int=20, bonus_mp=50, bonus_lck=10),
    Item('dark_hood','Dark Hood','Conceals your identity.',
         'helmet','helmet', 200, C.SHADOW,'🎭', bonus_spd=4, bonus_lck=12, bonus_def=5),
)

# ── Boots ─────────────────────────────────────────────────────────────────────
_reg(
    Item('leather_boots','Leather Boots','Comfortable footwear.',
         'boots','boots', 35, C.BROWN,'👢', bonus_spd=3),
    Item('iron_boots','Iron Boots','Heavy but protective.',
         'boots','boots', 100, C.SILVER,'👢', bonus_def=8, bonus_spd=-1),
    Item('boots_of_speed','Boots of Speed','Enchanted for swiftness.',
         'boots','boots', 350, C.BGREEN,'👢', bonus_spd=12, bonus_lck=4),
    Item('shadow_boots','Shadow Boots','Move without sound.',
         'boots','boots', 280, C.SHADOW,'👢', bonus_spd=10, bonus_lck=8),
)

# ── Accessories ───────────────────────────────────────────────────────────────
_reg(
    Item('iron_ring','Iron Ring','A plain ring.',
         'accessory','accessory', 30, C.SILVER,'💍', bonus_def=2),
    Item('lucky_charm','Lucky Charm','A four-leaf clover charm.',
         'accessory','accessory', 80, C.BGREEN,'🍀', bonus_lck=10),
    Item('mana_crystal','Mana Crystal','Pulses with arcane energy.',
         'accessory','accessory', 150, C.BCYAN,'💎', bonus_mp=40, bonus_int=5),
    Item('berserker_ring','Berserker Ring','Fuels bloodlust.',
         'accessory','accessory', 250, C.BRED,'💍', bonus_atk=10, bonus_spd=5),
    Item('phoenix_pendant','Phoenix Pendant','Auto-revives once per battle.',
         'accessory','accessory', 600, C.FIRE,'🔥', bonus_hp=30, revive=True),
    Item('amulet_of_power','Amulet of Power','A relic of immense power.',
         'accessory','accessory', 900, C.GOLD,'📿', bonus_atk=15, bonus_int=15, bonus_hp=50),
)

# ── Potions & Consumables ─────────────────────────────────────────────────────
_reg(
    Item('health_potion','Health Potion','Restores 50 HP.',
         'potion', None, 25, C.BRED,'🧪', heal_hp=50),
    Item('large_health','Large Health Potion','Restores 150 HP.',
         'potion', None, 60, C.BRED,'🧪', heal_hp=150),
    Item('mega_health','Mega Health Potion','Fully restores HP.',
         'potion', None, 150, C.BRED,'🧪', heal_hp=9999),
    Item('mana_potion','Mana Potion','Restores 40 MP.',
         'potion', None, 30, C.BCYAN,'🧪', heal_mp=40),
    Item('large_mana','Large Mana Potion','Restores 120 MP.',
         'potion', None, 75, C.BCYAN,'🧪', heal_mp=120),
    Item('elixir','Elixir','Restores 100 HP and 60 MP.',
         'potion', None, 80, C.PURPLE,'🧪', heal_hp=100, heal_mp=60),
    Item('rejuvenation','Rejuvenation Potion','Restores full HP and MP.',
         'potion', None, 300, C.GOLD,'🧪', heal_hp=9999, heal_mp=9999),

    # Key items
    Item('dungeon_key','Dungeon Key','Opens the door to the dark dungeon.',
         'key', None, 0, C.GOLD,'🗝', ),
    Item('castle_key','Castle Key','Grants access to the demon castle.',
         'key', None, 0, C.GOLD,'🗝', ),
    Item('ancient_relic','Ancient Relic','A mysterious artifact of great power.',
         'key', None, 0, C.PURPLE,'🏺', ),
)


def get_item(item_id: str) -> Optional[Item]:
    return _ITEMS.get(item_id)

def all_items():
    return dict(_ITEMS)

SHOP_STOCK = {
    'town': ['rusty_sword','dagger','leather_armor','leather_boots','iron_ring',
             'health_potion','mana_potion','elixir'],
    'forest_camp': ['iron_sword','chain_mail','iron_helm','leather_boots',
                    'health_potion','mana_potion','lucky_charm'],
    'dungeon': ['steel_sword','crystal_staff','shadow_dagger','plate_armor',
                'mage_robe','shadow_cloak','dark_hood','shadow_boots',
                'large_health','large_mana','elixir','mana_crystal'],
    'castle': ['silver_sword','holy_sword','arcane_robe','dragon_scale',
               'crown_of_wisdom','boots_of_speed','berserker_ring','phoenix_pendant',
               'mega_health','rejuvenation'],
    'final': ['dragon_slayer','archmage_staff','void_blade','amulet_of_power',
              'mega_health','rejuvenation'],
}
