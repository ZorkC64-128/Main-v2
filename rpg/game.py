"""Main game loop and screens."""
import random
import time
import sys
from .colors import C, gradient_text
from .character import Player, ALL_CLASSES, SKILLS
from .monsters import get_monster, random_encounter, MONSTERS
from .items import get_item, SHOP_STOCK, all_items
from .world import (LOCATIONS, NPCS, QUESTS, Location, NPC,
                    get_npc_dialogue, can_enter, describe_location)
from .combat import run_battle
from .save_load import save_game, load_game, list_saves, delete_save
from . import ui


# ── Title Screen ──────────────────────────────────────────────────────────────

TITLE_ART = f"""
{C.GOLD}  ╔═══════════════════════════════════════════════════════╗
{C.GOLD}  ║                                                       ║
{C.GOLD}  ║  {C.BRED}  ██████╗  ██████╗  ██████╗     {C.GOLD}                    ║
{C.GOLD}  ║  {C.BRED} ██╔════╝ ██╔═══██╗ ██╔══██╗    {C.GOLD}                    ║
{C.GOLD}  ║  {C.BYELLOW}  ██████╗  ██║   ██║ ██████╔╝    {C.GOLD}                    ║
{C.GOLD}  ║  {C.BYELLOW} ╚════██║ ██║   ██║ ██╔══██╗    {C.GOLD}                    ║
{C.GOLD}  ║  {C.ORANGE} ██████╔╝ ╚██████╔╝ ██║  ██║    {C.GOLD}                    ║
{C.GOLD}  ║  {C.ORANGE} ╚═════╝   ╚═════╝  ╚═╝  ╚═╝    {C.GOLD}                    ║
{C.GOLD}  ║                                                       ║
{C.GOLD}  ║    {C.PURPLE}██████╗  ██████╗  ██████╗                         {C.GOLD}║
{C.GOLD}  ║    {C.PURPLE}██╔══██╗ ██╔══██╗ ██╔════╝                        {C.GOLD}║
{C.GOLD}  ║    {C.BCYAN}██████╔╝ ██████╔╝ ██║  ███╗                       {C.GOLD}║
{C.GOLD}  ║    {C.BCYAN}██╔══██╗ ██╔═══╝  ██║   ██║                       {C.GOLD}║
{C.GOLD}  ║    {C.BMAGENTA}██║  ██║ ██║      ╚██████╔╝                       {C.GOLD}║
{C.GOLD}  ║    {C.BMAGENTA}╚═╝  ╚═╝ ╚═╝       ╚═════╝                        {C.GOLD}║
{C.GOLD}  ║                                                       ║
{C.GOLD}  ║  {C.SILVER}        ⚔  Chronicles of the Fallen Realm  ⚔        {C.GOLD}║
{C.GOLD}  ║                                                       ║
{C.GOLD}  ╚═══════════════════════════════════════════════════════╝{C.RESET}
"""

SUBTITLE = f'{C.SILVER}A beautiful ASCII Role-Playing Game{C.RESET}'


def show_title():
    ui.clear()
    print(TITLE_ART)
    print(ui.center_text(SUBTITLE, 62))
    print()


# ── Character Creation ────────────────────────────────────────────────────────

def create_character() -> Player:
    ui.clear()
    ui.section_header('CHARACTER CREATION', color=C.GOLD)
    print()
    ui.slow_print(f'  {C.SILVER}Welcome, hero. Your legend begins now...{C.RESET}', 0.04)
    print()

    # Name
    while True:
        try:
            name = input(f'  {C.GOLD}Enter your name{C.RESET}: ').strip()
        except EOFError:
            name = 'Hero'
        if name:
            break
        print(f'  {C.BRED}Please enter a name.{C.RESET}')

    # Class selection
    print()
    ui.section_header('CHOOSE YOUR CLASS', color=C.BCYAN)
    print()

    for i, cls in enumerate(ALL_CLASSES, 1):
        print(f'  {C.GOLD}{C.BOLD}[{i}]{C.RESET} {cls.color}{C.BOLD}{cls.icon} {cls.name}{C.RESET}')
        for line in cls.ascii_art:
            print(f'       {line}')
        print(f'       {C.SILVER}{cls.description}{C.RESET}')
        print(f'       {C.BRED}ATK:{cls.base_atk}{C.RESET}  '
              f'{C.BCYAN}DEF:{cls.base_def}{C.RESET}  '
              f'{C.BGREEN}HP:{cls.base_hp}{C.RESET}  '
              f'{C.BLUE}MP:{cls.base_mp}{C.RESET}  '
              f'{C.GOLD}SPD:{cls.base_spd}{C.RESET}  '
              f'{C.PURPLE}INT:{cls.base_int}{C.RESET}')
        print()

    while True:
        try:
            raw = input(f'  {C.GOLD}◆ Choose class [1-{len(ALL_CLASSES)}]{C.RESET} > ').strip()
            idx = int(raw) - 1
            if 0 <= idx < len(ALL_CLASSES):
                cls = ALL_CLASSES[idx]
                break
        except (ValueError, EOFError):
            pass
        print(f'  {C.BRED}Invalid choice.{C.RESET}')

    player = Player(name, cls)

    ui.clear()
    print()
    print(ui.center_text(f'{C.GOLD}★ {name} the {cls.color}{cls.name}{C.RESET} {C.GOLD}★{C.RESET}', 60))
    print()
    for line in cls.ascii_art:
        print(ui.center_text(line, 60))
    print()
    ui.slow_print(f'  {C.SILVER}{cls.description}{C.RESET}', 0.03)
    print()
    ui.slow_print(f'  {C.BGREEN}Your adventure begins in Ashenvale Village.{C.RESET}', 0.04)
    print()
    ui.pause('Press ENTER to begin your journey...')

    return player


# ── Shop ──────────────────────────────────────────────────────────────────────

def run_shop(player: Player, shop_id: str):
    stock_ids = SHOP_STOCK.get(shop_id, [])
    items = [get_item(iid) for iid in stock_ids if get_item(iid)]

    while True:
        ui.clear()
        ui.section_header('SHOP', color=C.GOLD)
        print(f'\n  {C.GOLD}Your gold: {C.BYELLOW}{player.gold}{C.RESET} 💰\n')

        options = []
        for item in items:
            stat_str = item.stats_line()
            options.append(f'{item.display()}  {C.GOLD}{item.value}g{C.RESET}  {stat_str}')
        options.append(f'{C.SILVER}← Leave shop{C.RESET}')

        choice = ui.menu('BUY ITEMS', options, color=C.GOLD, prompt='Buy')

        if choice > len(items):
            break

        item = items[choice - 1]
        if player.gold < item.value:
            print(f'\n  {C.BRED}Not enough gold! Need {item.value}g.{C.RESET}')
            ui.pause()
            continue

        player.gold -= item.value
        player.inventory.append(item)
        print(f'\n  {C.BGREEN}✦ Purchased {item.display()}!{C.RESET}')
        ui.pause()


# ── Inventory ─────────────────────────────────────────────────────────────────

def manage_inventory(player: Player):
    while True:
        ui.clear()
        ui.section_header('INVENTORY', color=C.BCYAN)
        print()

        # Equipment
        print(f'  {C.GOLD}── Equipped ──{C.RESET}')
        for slot in ['weapon', 'armor', 'helmet', 'boots', 'accessory']:
            item = player.equipment.get(slot)
            slot_str = f'{C.SILVER}{slot.capitalize():<10}{C.RESET}'
            item_str = item.display() if item else f'{C.SHADOW}[Empty]{C.RESET}'
            print(f'  {slot_str} {item_str}')
        print()

        if not player.inventory:
            print(f'  {C.SHADOW}Inventory is empty.{C.RESET}')
            print()
            ui.pause()
            return

        print(f'  {C.GOLD}── Items ({len(player.inventory)}) ──{C.RESET}')
        options = []
        for item in player.inventory:
            options.append(f'{item.display()}  {C.SILVER}{item.description}{C.RESET}')
        options.append(f'{C.SILVER}← Back{C.RESET}')

        choice = ui.menu('SELECT ITEM', options, color=C.BCYAN, prompt='Item')
        if choice > len(player.inventory):
            return

        item = player.inventory[choice - 1]

        # Sub-menu: equip/use/drop
        sub_opts = []
        if item.slot:
            sub_opts.append(f'{C.BGREEN}Equip{C.RESET}')
        if item.item_type == 'potion':
            sub_opts.append(f'{C.BCYAN}Use{C.RESET}')
        sub_opts.append(f'{C.BRED}Drop{C.RESET}')
        sub_opts.append(f'{C.SILVER}Cancel{C.RESET}')

        sc = ui.menu(item.name, sub_opts, color=C.BGREEN, prompt='Action')

        action = sub_opts[sc - 1]

        if 'Equip' in action:
            old = player.equip(item)
            player.inventory.remove(item)
            if old:
                player.inventory.append(old)
                print(f'\n  {C.BYELLOW}Unequipped {old.display()}{C.RESET}')
            print(f'  {C.BGREEN}✦ Equipped {item.display()}!{C.RESET}')
            print()
            print(f'  {item.stats_line()}')
            ui.pause()
        elif 'Use' in action:
            if item.heal_hp:
                amt = item.heal_hp if item.heal_hp < 9000 else player.max_hp
                actual = player.heal(amt)
                print(f'\n  {C.BGREEN}✦ Used {item.name}! Restored {actual} HP!{C.RESET}')
            if item.heal_mp:
                amt = item.heal_mp if item.heal_mp < 9000 else player.max_mp
                actual = player.restore_mp(amt)
                print(f'  {C.BCYAN}✦ Restored {actual} MP!{C.RESET}')
            player.inventory.remove(item)
            ui.pause()
        elif 'Drop' in action:
            if ui.confirm(f'Drop {item.name}?', default=False):
                player.inventory.remove(item)
                print(f'\n  {C.SILVER}Dropped {item.name}.{C.RESET}')
                ui.pause()


# ── NPC Interaction ───────────────────────────────────────────────────────────

def talk_to_npc(player: Player, npc_id: str):
    npc = NPCS.get(npc_id)
    if not npc:
        return

    ui.clear()
    print()
    print(f'  {npc.color}{npc.icon} {C.BOLD}{npc.name}{C.RESET}')
    print()

    dialogue = get_npc_dialogue(npc, player.flags)
    for line in dialogue:
        ui.slow_print(f'  {line}', delay=0.025)
    print()

    options = []

    # Quest
    if npc.quest_id:
        quest = QUESTS.get(npc.quest_id)
        if quest:
            if quest.id not in player.quests_completed:
                prereqs_done = all(q in player.quests_completed for q in quest.prerequisite_quests)
                req_flag = not quest.required_flag or player.flags.get(quest.required_flag, False)
                if prereqs_done and req_flag:
                    options.append(f'📜 Quest: {C.BYELLOW}{quest.title}{C.RESET}')
                elif quest.id in player.quests_completed:
                    pass
            else:
                options.append(f'{C.BGREEN}✓ Quest complete: {quest.title}{C.RESET}')

    # Shop
    if npc.shop_id:
        options.append(f'🛒 {C.GOLD}Open Shop{C.RESET}')

    # Inn
    if npc_id == 'innkeeper':
        options.append(f'🏠 {C.BGREEN}Rest (30 gold){C.RESET}')

    options.append(f'{C.SILVER}Goodbye{C.RESET}')

    if not options:
        ui.pause()
        return

    choice = ui.menu(f'Talk to {npc.name}', options, color=npc.color, prompt='Option')
    selected = options[choice - 1]

    if '← Goodbye' in selected or 'Goodbye' in selected:
        return
    elif 'Quest' in selected and '✓' not in selected:
        _show_quest(player, npc.quest_id)
    elif 'Open Shop' in selected:
        run_shop(player, npc.shop_id)
    elif 'Rest' in selected:
        _inn_rest(player)


def _show_quest(player: Player, quest_id: str):
    quest = QUESTS.get(quest_id)
    if not quest:
        return

    ui.clear()
    print()
    lines = [
        f'{C.GOLD}{C.BOLD}{quest.title}{C.RESET}',
        '',
        f'{C.SILVER}{quest.description}{C.RESET}',
        '',
        f'{C.BYELLOW}Rewards:{C.RESET}',
        f'  {C.GOLD}💰 {quest.reward_gold} gold{C.RESET}',
        f'  {C.BYELLOW}★  {quest.reward_xp} XP{C.RESET}',
    ]
    from .items import get_item as gi
    for iid in quest.reward_items:
        item = gi(iid)
        if item:
            lines.append(f'  {C.BGREEN}✦  {item.display()}{C.RESET}')

    for l in ui.bordered_text(lines, style=ui.DOUBLE, color=C.GOLD,
                               title='QUEST', title_color=C.BYELLOW):
        print(l)
    print()
    ui.pause()


def _inn_rest(player: Player):
    if player.gold < 30:
        print(f'\n  {C.BRED}You don\'t have enough gold! (30g required){C.RESET}\n')
        ui.pause()
        return
    player.gold -= 30
    player.rest()
    print()
    ui.slow_print(f'  {C.BGREEN}✦ You rest and wake up fully refreshed!{C.RESET}', 0.04)
    print(f'  {C.BRED}HP{C.RESET}: {C.BGREEN}{player.hp}/{player.max_hp}{C.RESET}  '
          f'{C.BCYAN}MP{C.RESET}: {C.BCYAN}{player.mp}/{player.max_mp}{C.RESET}')
    ui.pause()


# ── Location Screen ───────────────────────────────────────────────────────────

def explore_location(player: Player, loc_id: str) -> str:
    """
    Explore a location. Returns next location ID or 'quit'.
    """
    loc = LOCATIONS.get(loc_id)
    if not loc:
        return 'town'

    player.location = loc_id
    describe_location(loc)

    while True:
        options = []

        # NPCs
        for npc_id in loc.npcs:
            npc = NPCS.get(npc_id)
            if npc:
                options.append(('npc', npc_id,
                                 f'{npc.color}{npc.icon} Talk to {npc.name}{C.RESET}'))

        # Explore (random encounter)
        if loc.encounters:
            options.append(('explore', None,
                             f'{C.BGREEN}🗺  Explore the area{C.RESET}'))

        # Boss fight
        if loc.boss_id and not player.flags.get(loc.boss_flag, False):
            boss = MONSTERS.get(loc.boss_id)
            if boss:
                options.append(('boss', loc.boss_id,
                                 f'{C.BRED}⚔  Challenge: {boss.name}{C.RESET}'
                                 f'  {C.SHADOW}[BOSS]{C.RESET}'))

        # Travel
        for dest_id in loc.connections:
            dest = LOCATIONS.get(dest_id)
            if dest:
                can = can_enter(dest, player.flags)
                lock = '' if can else f'  {C.BRED}[🔒 Requires: {dest.required_flag}]{C.RESET}'
                options.append(('travel', dest_id,
                                 f'{C.BCYAN}→ Travel to: {dest.color}{dest.name}{C.RESET}'
                                 f'{C.SILVER}  {dest.short_desc}{C.RESET}{lock}'))

        # Character / inventory
        options.append(('char', None, f'{C.PURPLE}📊 Character & Inventory{C.RESET}'))

        # Save
        options.append(('save', None, f'{C.GOLD}💾 Save Game{C.RESET}'))

        # Quit
        options.append(('quit', None, f'{C.SILVER}⏻  Quit to menu{C.RESET}'))

        labels = [o[2] for o in options]
        choice = ui.menu(loc.name, labels, color=loc.color, prompt='Action') - 1
        action, target, _ = options[choice]

        if action == 'npc':
            talk_to_npc(player, target)

        elif action == 'explore':
            result = _do_random_encounter(player, loc)
            if result == 'lose':
                return 'lose'

        elif action == 'boss':
            _do_boss(player, loc, target)

        elif action == 'travel':
            dest = LOCATIONS[target]
            if not can_enter(dest, player.flags):
                print(f'\n  {C.BRED}You need to: {dest.required_flag}{C.RESET}\n')
                ui.pause()
            else:
                return target

        elif action == 'char':
            _character_screen(player)

        elif action == 'save':
            _save_menu(player)

        elif action == 'quit':
            return 'quit'

        # Refresh location display
        describe_location(loc)


def _do_random_encounter(player: Player, loc: Location) -> str:
    if random.random() > 0.65:
        print(f'\n  {C.BGREEN}You explore peacefully. Nothing happens.{C.RESET}\n')
        ui.pause()
        return 'safe'
    monster = random_encounter(loc.encounters)
    result = run_battle(player, monster)
    if result == 'lose':
        _handle_death(player)
        return 'lose'
    return result


def _do_boss(player: Player, loc: Location, boss_id: str):
    boss = get_monster(boss_id)
    print()
    print(ui.center_text(f'{C.BRED}★ BOSS BATTLE ★{C.RESET}', 60))
    ui.slow_print(f'\n  {C.BRED}⚠ WARNING:{C.RESET} {C.BYELLOW}{boss.name} awaits!{C.RESET}', 0.03)
    print(f'  {C.SILVER}{boss.description}{C.RESET}')
    print()
    if not ui.confirm(f'Challenge {boss.name}?'):
        return

    result = run_battle(player, boss)
    if result == 'win':
        player.flags[loc.boss_flag] = True
        _boss_victory_fanfare(boss, loc)
        _give_quest_reward(player, loc.boss_flag)
    elif result == 'lose':
        _handle_death(player)


def _boss_victory_fanfare(boss, loc):
    print()
    print(ui.center_text(f'{C.GOLD}✦✦✦ BOSS DEFEATED! ✦✦✦{C.RESET}', 60))
    print()
    ui.slow_print(f'  {C.BYELLOW}The {boss.name} has been vanquished!{C.RESET}', 0.04)
    if loc.boss_flag == 'forest_cleared':
        ui.slow_print(f'  {C.BGREEN}The forest corruption begins to fade...{C.RESET}', 0.03)
    elif loc.boss_flag == 'dungeon_cleared':
        ui.slow_print(f'  {C.BCYAN}The Lich King crumbles to dust. A key falls to the floor...{C.RESET}', 0.03)
    elif loc.boss_flag == 'castle_cleared':
        ui.slow_print(f'  {C.PURPLE}A blinding light fills the castle as the Demon Lord screams...{C.RESET}', 0.03)
        ui.slow_print(f'  {C.GOLD}  ★ THE REALM IS SAVED! ★  {C.RESET}', 0.06)
    elif loc.boss_flag == 'dragon_slain':
        _show_ending(boss)
    print()
    ui.pause()


def _give_quest_reward(player: Player, flag: str):
    """Give rewards for the quest associated with this flag."""
    flag_to_quest = {q.completion_flag: q for q in QUESTS.values()}
    quest = flag_to_quest.get(flag)
    if not quest or quest.id in player.quests_completed:
        return

    player.quests_completed.append(quest.id)
    player.gold += quest.reward_gold
    lvl_msgs = player.gain_xp(quest.reward_xp)

    print()
    print(f'  {C.GOLD}★ Quest Complete: {quest.title} ★{C.RESET}')
    print(f'  {C.GOLD}💰 +{quest.reward_gold} gold{C.RESET}')
    print(f'  {C.BYELLOW}★  +{quest.reward_xp} XP{C.RESET}')

    from .items import get_item as gi
    for iid in quest.reward_items:
        item = gi(iid)
        if item:
            player.inventory.append(item)
            print(f'  {C.BGREEN}✦  Received: {item.display()}{C.RESET}')

    for m in lvl_msgs:
        print(f'  {m}')

    print()
    ui.pause()


def _handle_death(player: Player):
    """Handle player death — restore at half HP."""
    print()
    ui.slow_print(f'  {C.BRED}You have been defeated...{C.RESET}', 0.05)
    ui.slow_print(f'  {C.SILVER}A kindly stranger drags you back to Ashenvale...{C.RESET}', 0.04)
    time.sleep(1)
    player.hp = max(1, player.max_hp // 4)
    player.mp = max(0, player.max_mp // 4)
    player.location = 'town'
    gold_lost = player.gold // 10
    player.gold = max(0, player.gold - gold_lost)
    if gold_lost:
        print(f'  {C.BRED}You lost {gold_lost} gold.{C.RESET}')
    print()
    ui.pause()


def _show_ending(boss):
    """Show the ultimate ending."""
    ui.clear()
    print()
    ending = f"""
{C.GOLD}╔══════════════════════════════════════════════════════════╗
{C.GOLD}║                                                          ║
{C.GOLD}║  {C.BYELLOW}★★★  CONGRATULATIONS, LEGENDARY HERO!  ★★★{C.GOLD}          ║
{C.GOLD}║                                                          ║
{C.GOLD}║  {C.BWHITE}You have achieved the impossible.{C.GOLD}                     ║
{C.GOLD}║                                                          ║
{C.GOLD}║  {C.SILVER}You cleared the Verdant Forest,{C.GOLD}                       ║
{C.GOLD}║  {C.BCYAN}descended into the Dark Dungeon,{C.GOLD}                      ║
{C.GOLD}║  {C.BRED}stormed Castle Malachar,{C.GOLD}                              ║
{C.GOLD}║  {C.FIRE}and slain the Elder Dragon itself.{C.GOLD}                    ║
{C.GOLD}║                                                          ║
{C.GOLD}║  {C.BGREEN}Songs will be sung of your deeds for generations.{C.GOLD}     ║
{C.GOLD}║  {C.PURPLE}The realm is at peace, thanks to you.{C.GOLD}                 ║
{C.GOLD}║                                                          ║
{C.GOLD}║  {C.GOLD}           ◆  THE END  ◆{C.GOLD}                               ║
{C.GOLD}║                                                          ║
{C.GOLD}╚══════════════════════════════════════════════════════════╝{C.RESET}
    """
    print(ending)
    ui.pause('Press ENTER to return to the main menu...')


# ── Character Screen ──────────────────────────────────────────────────────────

def _character_screen(player: Player):
    while True:
        ui.clear()
        print()
        ui.stats_panel(player)
        print()

        # Show active quests
        active_quests = []
        for quest in QUESTS.values():
            if quest.id not in player.quests_completed:
                if (not quest.required_flag or player.flags.get(quest.required_flag)):
                    prereqs_done = all(q in player.quests_completed for q in quest.prerequisite_quests)
                    if prereqs_done:
                        active_quests.append(quest)

        if active_quests:
            print(f'  {C.GOLD}── Active Quests ──{C.RESET}')
            for q in active_quests:
                print(f'  {C.BYELLOW}◆{C.RESET} {q.title}')
            print()

        choice = ui.menu('CHARACTER', ['📦 Inventory', '← Back'],
                         color=C.PURPLE, prompt='Option')
        if choice == 1:
            manage_inventory(player)
        else:
            return


# ── Save Menu ─────────────────────────────────────────────────────────────────

def _save_menu(player: Player):
    saves = list_saves()
    options = []
    for slot, info in saves:
        options.append(f'Slot {slot}: {info}')
    options.append(f'{C.SILVER}Cancel{C.RESET}')

    choice = ui.menu('SAVE GAME', options, color=C.GOLD, prompt='Slot')
    if choice <= len(saves):
        slot = saves[choice - 1][0]
        if save_game(player, slot):
            print(f'\n  {C.BGREEN}✦ Game saved to slot {slot}!{C.RESET}\n')
        ui.pause()


# ── Main Menu ─────────────────────────────────────────────────────────────────

def main_menu():
    while True:
        show_title()
        choice = ui.menu(
            'MAIN MENU',
            ['⚔  New Game', '💾 Load Game', '📖 About', '⏻  Quit'],
            color=C.GOLD, style=ui.DOUBLE, prompt='Select'
        )

        if choice == 1:
            player = create_character()
            run_game(player)
        elif choice == 2:
            player = _load_menu()
            if player:
                run_game(player)
        elif choice == 3:
            _show_about()
        elif choice == 4:
            print(f'\n  {C.SILVER}Thank you for playing!{C.RESET}\n')
            break


def _load_menu():
    saves = list_saves()
    options = []
    for slot, info in saves:
        options.append(f'Slot {slot}: {info}')
    options.append(f'{C.SILVER}← Back{C.RESET}')

    choice = ui.menu('LOAD GAME', options, color=C.BCYAN, prompt='Slot')
    if choice > len(saves):
        return None

    slot = saves[choice - 1][0]
    player = load_game(slot)
    if player:
        print(f'\n  {C.BGREEN}✦ Game loaded!{C.RESET}\n')
        time.sleep(0.5)
    else:
        print(f'\n  {C.BRED}No save found in that slot.{C.RESET}\n')
        ui.pause()
    return player


def _show_about():
    ui.clear()
    lines = [
        f'{C.GOLD}ASCII RPG: Chronicles of the Fallen Realm{C.RESET}',
        '',
        f'{C.SILVER}A full-featured terminal role-playing game.{C.RESET}',
        '',
        f'{C.BWHITE}Features:{C.RESET}',
        f'  {C.BGREEN}• 4 unique character classes{C.RESET}',
        f'  {C.BCYAN}• 15+ skills and spells{C.RESET}',
        f'  {C.BRED}• 14+ enemy types with ASCII art{C.RESET}',
        f'  {C.PURPLE}• 4 major boss battles{C.RESET}',
        f'  {C.GOLD}• 4 quests with rich story{C.RESET}',
        f'  {C.ORANGE}• Full equipment system{C.RESET}',
        f'  {C.BGREEN}• Status effects in combat{C.RESET}',
        f'  {C.SILVER}• Save/load system{C.RESET}',
        '',
        f'{C.GOLD}Built with ♥ using pure Python + ANSI colors{C.RESET}',
    ]
    for l in ui.bordered_text(lines, style=ui.DOUBLE, color=C.GOLD,
                               title='ABOUT', title_color=C.BYELLOW, min_width=44):
        print(l)
    print()
    ui.pause()


# ── Game Loop ─────────────────────────────────────────────────────────────────

def run_game(player: Player):
    """Main game loop."""
    current_loc = player.location or 'town'

    while True:
        result = explore_location(player, current_loc)

        if result == 'quit':
            if ui.confirm('Save before quitting?'):
                _save_menu(player)
            break
        elif result == 'lose':
            # Player was killed; respawn in town
            current_loc = 'town'
        elif result in LOCATIONS:
            current_loc = result
        else:
            current_loc = 'town'
