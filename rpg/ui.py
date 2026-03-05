"""Terminal UI rendering system."""
import os
import sys
import time
import shutil
from .colors import C, colorize, bar


def get_terminal_size():
    size = shutil.get_terminal_size((80, 24))
    return size.columns, size.lines


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def move_cursor(x, y):
    sys.stdout.write(f'\033[{y};{x}H')
    sys.stdout.flush()


def hide_cursor():
    sys.stdout.write('\033[?25l')
    sys.stdout.flush()


def show_cursor():
    sys.stdout.write('\033[?25h')
    sys.stdout.flush()


def slow_print(text, delay=0.03, newline=True):
    """Print text character by character for dramatic effect."""
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    if newline:
        print()


def fast_print(text, delay=0.008):
    slow_print(text, delay=delay)


# ── Box-drawing characters ────────────────────────────────────────────────────
SINGLE = dict(tl='┌', tr='┐', bl='└', br='┘', h='─', v='│',
              lt='├', rt='┤', tt='┬', bt='┴', cross='┼')
DOUBLE = dict(tl='╔', tr='╗', bl='╚', br='╝', h='═', v='║',
              lt='╠', rt='╣', tt='╦', bt='╩', cross='╬')
HEAVY  = dict(tl='┏', tr='┓', bl='┗', br='┛', h='━', v='┃',
              lt='┣', rt='┫', tt='┳', bt='┻', cross='╋')
ROUND  = dict(tl='╭', tr='╮', bl='╰', br='╯', h='─', v='│',
              lt='├', rt='┤', tt='┬', bt='┴', cross='┼')


def box(width, height, style=DOUBLE, color=C.CYAN, title='', title_color=C.GOLD):
    """Render a box as a list of strings."""
    s = style
    lines = []
    # Top border
    if title:
        pad = width - 4 - len(title)
        left = pad // 2
        right = pad - left
        top = (color + s['tl'] + s['h'] * (left + 1) + C.RESET +
               ' ' + title_color + C.BOLD + title + C.RESET +
               ' ' + color + s['h'] * (right + 1) + s['tr'] + C.RESET)
    else:
        top = color + s['tl'] + s['h'] * (width - 2) + s['tr'] + C.RESET
    lines.append(top)
    # Middle rows
    for _ in range(height - 2):
        lines.append(color + s['v'] + C.RESET + ' ' * (width - 2) + color + s['v'] + C.RESET)
    # Bottom border
    lines.append(color + s['bl'] + s['h'] * (width - 2) + s['br'] + C.RESET)
    return lines


def bordered_text(lines, style=ROUND, color=C.CYAN, title='',
                  title_color=C.GOLD, padding=1, min_width=0):
    """Wrap a list of text lines in a decorative border."""
    raw_lines = [_strip_ansi(l) for l in lines]
    inner_w = max((max(len(l) for l in raw_lines) if raw_lines else 0),
                  min_width, len(title) + 4)
    width = inner_w + padding * 2 + 2
    s = style

    out = []
    # Top
    if title:
        pad_total = width - 4 - len(title)
        lp = pad_total // 2
        rp = pad_total - lp
        out.append(color + s['tl'] + s['h'] * (lp + 1) + C.RESET +
                   ' ' + title_color + C.BOLD + title + C.RESET +
                   ' ' + color + s['h'] * (rp + 1) + s['tr'] + C.RESET)
    else:
        out.append(color + s['tl'] + s['h'] * (width - 2) + s['tr'] + C.RESET)

    sp = ' ' * padding
    for i, line in enumerate(lines):
        raw_len = len(raw_lines[i])
        pad_r = ' ' * (inner_w - raw_len)
        out.append(color + s['v'] + C.RESET + sp + line + pad_r + sp + color + s['v'] + C.RESET)

    out.append(color + s['bl'] + s['h'] * (width - 2) + s['br'] + C.RESET)
    return out


def center_text(text, width, fill=' '):
    raw = _strip_ansi(text)
    pad = max(0, width - len(raw))
    left = pad // 2
    right = pad - left
    return fill * left + text + fill * right


def _strip_ansi(s):
    """Remove ANSI escape codes for length calculations."""
    import re
    return re.sub(r'\033\[[0-9;]*m', '', s)


def print_centered(text, width=None):
    if width is None:
        width, _ = get_terminal_size()
    print(center_text(text, width))


def divider(width=None, char='─', color=C.CYAN):
    if width is None:
        width, _ = get_terminal_size()
    print(color + char * width + C.RESET)


def section_header(title, width=None, color=C.GOLD, bg=C.BG_DARK):
    if width is None:
        width, _ = get_terminal_size()
    pad = max(0, width - len(_strip_ansi(title)) - 4)
    lp = pad // 2
    rp = pad - lp
    line = bg + color + C.BOLD + ' ◆ ' + ' ' * lp + title + ' ' * rp + ' ◆ ' + C.RESET
    print(line)


def flash(text, times=3, delay=0.15):
    """Flash text for dramatic effect."""
    for i in range(times):
        sys.stdout.write('\r' + text)
        sys.stdout.flush()
        time.sleep(delay)
        sys.stdout.write('\r' + ' ' * len(_strip_ansi(text)))
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write('\r' + text + '\n')
    sys.stdout.flush()


def animate_bar(label, current, maximum, length=30, color=None):
    """Print an animated stat bar."""
    from .colors import health_color
    if color is None:
        color = health_color(current, maximum)
    filled = bar(current, maximum, length, fill_color=color)
    pct = f'{int(current/maximum*100):3d}%' if maximum else '  0%'
    print(f'  {C.SILVER}{label:<8}{C.RESET} {filled} {color}{current:>4}{C.SILVER}/{maximum:<4} {pct}{C.RESET}')


def stats_panel(player):
    """Render the player stats panel."""
    from .colors import health_color, mana_color, exp_color
    lines = []
    lines.append(f'{C.GOLD}{C.BOLD}⚔  {player.name}  ⚔{C.RESET}')
    lines.append(f'{C.SILVER}Class: {player.char_class.color}{player.char_class.name}{C.RESET}  '
                 f'{C.YELLOW}Level {player.level}{C.RESET}')
    lines.append('')

    hp_c = health_color(player.hp, player.max_hp)
    mp_c = mana_color(player.mp, player.max_mp)
    xp_c = exp_color(player.xp, player.xp_to_level)

    lines.append(f'{C.BRED}❤  HP{C.RESET} {bar(player.hp, player.max_hp, 18, fill_color=hp_c)} '
                 f'{hp_c}{player.hp}/{player.max_hp}{C.RESET}')
    lines.append(f'{C.BCYAN}✦  MP{C.RESET} {bar(player.mp, player.max_mp, 18, fill_color=mp_c)} '
                 f'{mp_c}{player.mp}/{player.max_mp}{C.RESET}')
    lines.append(f'{C.GOLD}★  XP{C.RESET} {bar(player.xp, player.xp_to_level, 18, fill_color=xp_c)} '
                 f'{xp_c}{player.xp}/{player.xp_to_level}{C.RESET}')
    lines.append('')
    lines.append(f'{C.BRED}ATK{C.RESET} {C.BWHITE}{player.attack:>3}{C.RESET}  '
                 f'{C.BCYAN}DEF{C.RESET} {C.BWHITE}{player.defense:>3}{C.RESET}  '
                 f'{C.GOLD}SPD{C.RESET} {C.BWHITE}{player.speed:>3}{C.RESET}')
    lines.append(f'{C.PURPLE}INT{C.RESET} {C.BWHITE}{player.intelligence:>3}{C.RESET}  '
                 f'{C.BGREEN}LCK{C.RESET} {C.BWHITE}{player.luck:>3}{C.RESET}  '
                 f'{C.GOLD}💰{C.RESET} {C.GOLD}{player.gold}{C.RESET}')

    for l in bordered_text(lines, style=DOUBLE, color=C.PURPLE,
                            title='CHARACTER', title_color=C.GOLD, min_width=38):
        print(l)


def menu(title, options, color=C.CYAN, select_color=C.GOLD,
         style=ROUND, prompt='Select'):
    """Display a menu and return user choice (1-indexed)."""
    print()
    lines = [f'{C.BWHITE}{title}{C.RESET}', '']
    for i, opt in enumerate(options, 1):
        lines.append(f'  {select_color}{C.BOLD}[{i}]{C.RESET} {C.BWHITE}{opt}{C.RESET}')
    for l in bordered_text(lines, style=style, color=color, padding=1):
        print(l)
    print()
    while True:
        try:
            raw = input(f'  {C.GOLD}◆ {prompt} [{select_color}1-{len(options)}{C.GOLD}]{C.RESET} > ').strip()
            val = int(raw)
            if 1 <= val <= len(options):
                return val
        except (ValueError, EOFError):
            pass
        print(f'  {C.BRED}Invalid choice. Enter a number 1-{len(options)}.{C.RESET}')


def confirm(prompt, default=True):
    """Yes/No prompt."""
    hint = '[Y/n]' if default else '[y/N]'
    try:
        ans = input(f'  {C.GOLD}◆ {prompt} {C.SILVER}{hint}{C.RESET} > ').strip().lower()
    except EOFError:
        return default
    if ans == '':
        return default
    return ans.startswith('y')


def pause(msg='Press ENTER to continue...'):
    try:
        input(f'\n  {C.SILVER}{msg}{C.RESET}')
    except EOFError:
        pass
