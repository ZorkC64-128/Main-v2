"""Turn-based combat system with animations."""
import random
import time
from .colors import C, bar, health_color, mana_color
from .character import Player, SKILLS
from .monsters import Monster, ABILITY_TEXT
from . import ui


def _strip(s):
    import re
    return re.sub(r'\033\[[0-9;]*m', '', s)


# ── Visual Effects ────────────────────────────────────────────────────────────

HIT_EFFECTS = [
    f'{C.BYELLOW}  * HIT! *  {C.RESET}',
    f'{C.BRED}  ★ STRIKE! ★  {C.RESET}',
    f'{C.GOLD}  ◆ IMPACT! ◆  {C.RESET}',
]

CRIT_EFFECTS = [
    f'{C.GOLD}★★ CRITICAL HIT! ★★{C.RESET}',
    f'{C.BYELLOW}⚡ DEVASTATING BLOW! ⚡{C.RESET}',
]

MISS_EFFECTS = [
    f'{C.SILVER}  ~ MISS! ~  {C.RESET}',
    f'{C.DIM}  · Dodged! ·  {C.RESET}',
]


def damage_color(dmg):
    if dmg >= 100:   return C.GOLD
    elif dmg >= 50:  return C.BRED
    elif dmg >= 25:  return C.BYELLOW
    else:            return C.WHITE


def print_combat_header(player: Player, monster: Monster):
    """Print the full combat display."""
    w = 60
    print()
    print(C.BBLUE + '═' * w + C.RESET)
    print(ui.center_text(f'{C.BRED}⚔  BATTLE  ⚔{C.RESET}', w))
    print(C.BBLUE + '═' * w + C.RESET)

    # Monster side
    print()
    for line in monster.ascii_art:
        print(ui.center_text(line, w))
    print()
    print(ui.center_text(
        f'{monster.color}{C.BOLD}{monster.name}{C.RESET}  {C.SILVER}Lv.{monster.level}{C.RESET}', w))

    hp_c = health_color(monster.hp, monster.max_hp)
    hp_bar = bar(monster.hp, monster.max_hp, 24, fill_color=hp_c)
    print(ui.center_text(
        f'{C.BRED}❤{C.RESET} {hp_bar} {hp_c}{monster.hp}/{monster.max_hp}{C.RESET}', w))

    if monster.status_effects:
        effs = '  '.join(f'{C.BYELLOW}[{e.upper()}]{C.RESET}'
                         for e in monster.status_effects)
        print(ui.center_text(effs, w))

    print()
    print(C.BBLUE + '─' * w + C.RESET)

    # Player side
    hp_c = health_color(player.hp, player.max_hp)
    mp_c = mana_color(player.mp, player.max_mp)
    print(f'  {player.char_class.color}{C.BOLD}{player.name}{C.RESET}  '
          f'{C.SILVER}Lv.{player.level}{C.RESET}')
    print(f'  {C.BRED}❤{C.RESET} {bar(player.hp, player.max_hp, 22, fill_color=hp_c)} '
          f'{hp_c}{player.hp}/{player.max_hp}{C.RESET}')
    print(f'  {C.BCYAN}✦{C.RESET} {bar(player.mp, player.max_mp, 22, fill_color=mp_c)} '
          f'{mp_c}{player.mp}/{player.max_mp}{C.RESET}')

    if player.status_effects:
        effs = '  '.join(f'{C.BYELLOW}[{e.upper()}]{C.RESET}'
                         for e in player.status_effects)
        print(f'  {effs}')

    print(C.BBLUE + '═' * w + C.RESET)
    print()


def print_battle_msg(msg, delay=0.04):
    """Print a battle message with delay."""
    print(f'  {msg}')
    time.sleep(delay)


def player_attack(player: Player, monster: Monster) -> list[str]:
    """Basic player attack. Returns list of messages."""
    msgs = []
    if player.is_stunned():
        return [f'{C.BYELLOW}  You are stunned and cannot act!{C.RESET}']
    if player.is_frozen():
        return [f'{C.ICE}  You are frozen!{C.RESET}']

    # Hit / miss
    dodge = 0.05 + monster.speed * 0.005
    if random.random() < dodge:
        return [random.choice(MISS_EFFECTS)]

    # Crit
    crit = random.random() < player.crit_chance
    base_dmg = max(1, player.total_attack - monster.defense // 2)
    dmg = int(base_dmg * (2.0 if crit else 1.0) * random.uniform(0.85, 1.15))

    actual, mult = monster.take_damage(dmg)
    dc = damage_color(actual)

    msgs.append(random.choice(CRIT_EFFECTS if crit else HIT_EFFECTS))
    msgs.append(f'  {C.BWHITE}Basic Attack{C.RESET}: {dc}{actual}{C.RESET} damage'
                + (f' {C.GOLD}(CRIT×2){C.RESET}' if crit else '')
                + (f' {C.BRED}(Weakness ×1.5){C.RESET}' if mult > 1 else
                   f' {C.SILVER}(Resist ×0.5){C.RESET}' if mult < 1 else ''))
    return msgs


def player_skill(player: Player, monster: Monster, skill_id: str) -> list[str]:
    """Use a player skill. Returns list of messages."""
    skill = SKILLS.get(skill_id)
    if not skill:
        return [f'{C.BRED}Unknown skill!{C.RESET}']

    if player.mp < skill.mp_cost:
        return [f'{C.BRED}Not enough MP! Need {skill.mp_cost} MP.{C.RESET}']

    if player.is_stunned():
        return [f'{C.BYELLOW}  You are stunned!{C.RESET}']
    if player.is_frozen() and skill_id != 'divine_shield':
        return [f'{C.ICE}  You are frozen!{C.RESET}']

    player.mp -= skill.mp_cost
    msgs = [f'  {skill.color}{skill.icon} {skill.name}!{C.RESET}']

    # Self-heal skills
    if skill.heal_mult > 0:
        heal_amt = int(player.max_hp * skill.heal_mult)
        actual = player.heal(heal_amt)
        msgs.append(f'  {C.BGREEN}✦ Restored {actual} HP!{C.RESET}')
    elif skill.heal_mult < 0:
        self_dmg = int(player.max_hp * abs(skill.heal_mult))
        player.hp = max(1, player.hp - self_dmg)
        msgs.append(f'  {C.BRED}★ Self-damage: {self_dmg} HP{C.RESET}')

    # Damage
    if skill.damage_mult > 0 or skill.magic_mult > 0:
        # Base damage
        phys = int(player.total_attack * skill.damage_mult * random.uniform(0.9, 1.1))
        mag  = int(player.intelligence * skill.magic_mult * random.uniform(0.9, 1.1))
        raw  = phys + mag
        dmg  = max(1, raw - (monster.defense // 3 if skill.magic_mult == 0 else 0))

        crit = random.random() < player.crit_chance
        if crit:
            dmg = int(dmg * 1.8)

        # Backstab: partial DEF ignore
        if skill_id == 'backstab':
            dmg = max(1, raw - monster.defense // 5)

        element = ''
        if 'fire' in skill_id or skill_id in ('fireball',):
            element = 'fire'
        elif 'ice' in skill_id or skill_id in ('ice_shard',):
            element = 'ice'
        elif 'holy' in skill_id or skill_id in ('smite', 'holy_strike'):
            element = 'holy'
        elif 'shadow' in skill_id or 'dark' in skill_id:
            element = 'dark'

        actual, mult = monster.take_damage(dmg, element)
        dc = damage_color(actual)

        msgs.append(random.choice(CRIT_EFFECTS if crit else HIT_EFFECTS))
        msgs.append(f'  {dc}{actual}{C.RESET} damage dealt'
                    + (f' {C.GOLD}(CRIT!){C.RESET}' if crit else '')
                    + (f' {C.BRED}(Weakness ×1.5){C.RESET}' if mult > 1 else
                       f' {C.SILVER}(Resist ×0.5){C.RESET}' if mult < 1 else ''))

    # Status effect
    if skill.status_effect and random.random() < skill.status_chance:
        monster.apply_status(skill.status_effect)
        eff_colors = {'burn': C.FIRE, 'freeze': C.ICE, 'poison': C.POISON,
                      'stun': C.BYELLOW, 'blind': C.SHADOW}
        ec = eff_colors.get(skill.status_effect, C.WHITE)
        msgs.append(f'  {ec}★ {monster.name} is now {skill.status_effect.upper()}ed!{C.RESET}')

    return msgs


def monster_turn(player: Player, monster: Monster) -> list[str]:
    """Monster takes its turn. Returns messages."""
    msgs = []

    # Status ticks
    msgs += monster.tick_status()
    if not monster.is_alive():
        return msgs

    # Stun / freeze check
    if 'stun' in monster.status_effects and monster.status_effects['stun'] > 0:
        msgs.append(f'  {C.BYELLOW}{monster.name} is stunned and skips its turn!{C.RESET}')
        return msgs
    if 'freeze' in monster.status_effects and monster.status_effects['freeze'] > 0:
        msgs.append(f'  {C.ICE}{monster.name} is frozen solid!{C.RESET}')
        return msgs

    action = monster.choose_action(player)

    # Special enrage at low HP
    hp_pct = monster.hp / monster.max_hp
    if hp_pct < 0.25 and monster.boss and random.random() < 0.3:
        action = 'enrage'

    if action == 'attack' or action not in ABILITY_TEXT:
        # Basic attack
        dodge = 0.05 + player.speed * 0.006 + player.dodge_chance
        if random.random() < dodge:
            msgs.append(f'  {random.choice(MISS_EFFECTS)} {monster.name} missed!')
            return msgs

        raw = max(1, monster.attack - player.total_defense // 2)
        dmg = int(raw * random.uniform(0.85, 1.15))
        player.hp = max(0, player.hp - dmg)
        dc = damage_color(dmg)
        msgs.append(f'  {monster.color}{monster.name}{C.RESET} attacks for {dc}{dmg}{C.RESET} damage!')
        return msgs

    # Named ability
    name_str, _, atk_mult, status, status_chance = ABILITY_TEXT[action]

    if action == 'flee':
        msgs.append(f'  {monster.name} {C.BGREEN}tried to flee!{C.RESET} (but couldn\'t escape)')
        return msgs
    if action in ('enrage', 'lich_form', 'shield_wall'):
        msgs.append(f'  {monster.name} uses {name_str}! {C.BRED}Power surges!{C.RESET}')
        # Just a boost turn
        return msgs
    if action in ('howl', 'rattle', 'dragon_roar'):
        msgs.append(f'  {monster.name} {name_str}! {C.SILVER}The air trembles!{C.RESET}')
        if status and random.random() < status_chance:
            player.apply_status(status)
            msgs.append(f'  {C.BYELLOW}You are {status.upper()}ed!{C.RESET}')
        return msgs
    if action in ('blood_drain', 'drain_life', 'soul_drain'):
        raw = max(1, int(monster.attack * 1.3) - player.total_defense // 2)
        dmg = int(raw * random.uniform(0.85, 1.15))
        player.hp = max(0, player.hp - dmg)
        heal = dmg // 2
        monster.hp = min(monster.max_hp, monster.hp + heal)
        dc = damage_color(dmg)
        msgs.append(f'  {monster.name} uses {name_str}! '
                    f'{dc}{dmg}{C.RESET} damage! Heals {C.BGREEN}{heal}{C.RESET} HP!')
        return msgs
    if action == 'hypnotize':
        msgs.append(f'  {monster.name} uses {name_str}!')
        if random.random() < 0.5:
            player.apply_status('stun', 2)
            msgs.append(f'  {C.BYELLOW}You are hypnotized! (Stunned 2 turns){C.RESET}')
        else:
            msgs.append(f'  {C.BGREEN}You resist the hypnosis!{C.RESET}')
        return msgs

    # Standard damage ability
    if atk_mult > 0:
        dodge = 0.05 + player.speed * 0.004 + player.dodge_chance
        if random.random() < dodge:
            msgs.append(f'  {monster.name} uses {name_str}... but you dodge!')
            return msgs
        raw = max(1, int(monster.attack * atk_mult) - player.total_defense // 2)
        dmg = int(raw * random.uniform(0.85, 1.15))
        player.hp = max(0, player.hp - dmg)
        dc = damage_color(dmg)
        msgs.append(f'  {monster.name} uses {name_str}! {dc}{dmg}{C.RESET} damage!')

        if status and random.random() < status_chance:
            player.apply_status(status)
            msgs.append(f'  {C.BYELLOW}★ You are {status.upper()}ed!{C.RESET}')

    return msgs


# ── Main Battle Loop ──────────────────────────────────────────────────────────

def run_battle(player: Player, monster: Monster) -> str:
    """
    Run a full battle. Returns 'win', 'lose', or 'flee'.
    """
    ui.clear()
    print_combat_header(player, monster)
    time.sleep(0.3)
    print_battle_msg(f'{C.BYELLOW}A wild {monster.color}{monster.name}{C.BYELLOW} '
                     f'appears!{C.RESET}', 0.5)
    time.sleep(0.5)
    player.dodge_chance = 0.0

    turn = 0
    while player.hp > 0 and monster.is_alive():
        turn += 1
        print()
        print(f'  {C.SILVER}─── Turn {turn} ───{C.RESET}')

        # Player status ticks
        tick_msgs = player.tick_status()
        for m in tick_msgs:
            print_battle_msg(m)
        if player.hp <= 0:
            break

        # --- Player action menu ---
        print()
        skill_opts = [SKILLS[sid] for sid in player.skills if sid in SKILLS]
        options = ['⚔  Attack', '✦  Skills', '🧪 Items', '🏃 Flee']
        choice = ui.menu('YOUR TURN', options, color=C.BBLUE,
                         select_color=C.GOLD, prompt='Action')

        msgs = []

        if choice == 1:
            # Basic attack
            msgs = player_attack(player, monster)
        elif choice == 2:
            # Skills
            if not skill_opts:
                msgs = [f'{C.BRED}No skills learned yet!{C.RESET}']
            else:
                sk_names = [f'{s.color}{s.icon} {s.name}{C.RESET}  '
                            f'[{C.BCYAN}{s.mp_cost}MP{C.RESET}]  '
                            f'{C.SILVER}{s.description}{C.RESET}'
                            for s in skill_opts]
                sk_names.append(f'{C.SILVER}← Back{C.RESET}')
                sc = ui.menu('SKILLS', sk_names, color=C.PURPLE, prompt='Skill')
                if sc <= len(skill_opts):
                    msgs = player_skill(player, monster, skill_opts[sc - 1].id)
                else:
                    continue
        elif choice == 3:
            # Items (potions)
            potions = [i for i in player.inventory if i.item_type == 'potion']
            if not potions:
                msgs = [f'{C.BRED}No consumable items!{C.RESET}']
            else:
                names = [f'{i.color}{i.name}{C.RESET}  {C.SILVER}{i.description}{C.RESET}'
                         for i in potions]
                names.append(f'{C.SILVER}← Back{C.RESET}')
                ic = ui.menu('USE ITEM', names, color=C.BGREEN, prompt='Item')
                if ic <= len(potions):
                    item = potions[ic - 1]
                    if item.heal_hp:
                        actual = player.heal(item.heal_hp if item.heal_hp < 9000 else player.max_hp)
                        msgs.append(f'  {C.BGREEN}Used {item.name}! Restored {actual} HP!{C.RESET}')
                    if item.heal_mp:
                        actual = player.restore_mp(item.heal_mp if item.heal_mp < 9000 else player.max_mp)
                        msgs.append(f'  {C.BCYAN}Restored {actual} MP!{C.RESET}')
                    player.inventory.remove(item)
                else:
                    continue
        elif choice == 4:
            # Flee
            flee_chance = 0.4 + (player.speed - monster.speed) * 0.03
            if random.random() < max(0.1, min(0.9, flee_chance)):
                print(f'\n  {C.BGREEN}★ You successfully fled!{C.RESET}\n')
                time.sleep(0.5)
                return 'flee'
            else:
                msgs = [f'  {C.BRED}★ Failed to flee!{C.RESET}']

        # Print player action messages
        ui.clear()
        print_combat_header(player, monster)
        for m in msgs:
            print_battle_msg(m)
        time.sleep(0.3)

        if not monster.is_alive():
            break

        # --- Monster turn ---
        print()
        print(f'  {C.BRED}─── Enemy Turn ───{C.RESET}')
        enemy_msgs = monster_turn(player, monster)
        for m in enemy_msgs:
            print_battle_msg(m)
        time.sleep(0.4)

        # Refresh display
        ui.clear()
        print_combat_header(player, monster)

    # ── Battle over ──────────────────────────────────────────────────────────
    if not monster.is_alive():
        return _victory(player, monster)
    else:
        return _defeat(player)


def _victory(player: Player, monster: Monster) -> str:
    print()
    print(ui.center_text(f'{C.GOLD}★★★ VICTORY! ★★★{C.RESET}', 60))
    print()

    gold = monster.gold_drop()
    player.gold += gold
    print(f'  {C.GOLD}💰 Found {gold} gold!{C.RESET}')

    xp = monster.xp_reward
    lvl_msgs = player.gain_xp(xp)
    print(f'  {C.BYELLOW}★  Gained {xp} XP!{C.RESET}')

    drops = monster.loot()
    from .items import get_item
    for item_id in drops:
        item = get_item(item_id)
        if item:
            player.inventory.append(item)
            print(f'  {C.BGREEN}✦  Found: {item.display()}{C.RESET}')

    if lvl_msgs:
        print()
        for m in lvl_msgs:
            print(f'  {m}')

    ui.pause()
    return 'win'


def _defeat(player: Player) -> str:
    print()
    print(ui.center_text(f'{C.BRED}★★★ DEFEATED! ★★★{C.RESET}', 60))
    print()
    ui.slow_print(f'  {C.SILVER}You have been defeated...{C.RESET}', delay=0.05)
    time.sleep(1)
    ui.pause()
    return 'lose'
