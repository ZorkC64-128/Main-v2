"""ANSI color and style system for the ASCII RPG."""

class C:
    """Color constants using ANSI escape codes."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    ITALIC = '\033[3m'
    UNDERLINE = '\033[4m'
    BLINK = '\033[5m'

    # Foreground colors
    BLACK   = '\033[30m'
    RED     = '\033[31m'
    GREEN   = '\033[32m'
    YELLOW  = '\033[33m'
    BLUE    = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN    = '\033[36m'
    WHITE   = '\033[37m'

    # Bright foreground
    BRED    = '\033[91m'
    BGREEN  = '\033[92m'
    BYELLOW = '\033[93m'
    BBLUE   = '\033[94m'
    BMAGENTA= '\033[95m'
    BCYAN   = '\033[96m'
    BWHITE  = '\033[97m'

    # Background colors
    BG_BLACK   = '\033[40m'
    BG_RED     = '\033[41m'
    BG_GREEN   = '\033[42m'
    BG_YELLOW  = '\033[43m'
    BG_BLUE    = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN    = '\033[46m'
    BG_WHITE   = '\033[47m'
    BG_BBLACK  = '\033[100m'

    # 256-color helpers
    @staticmethod
    def fg256(n):
        return f'\033[38;5;{n}m'

    @staticmethod
    def bg256(n):
        return f'\033[48;5;{n}m'

    # Semantic aliases
    GOLD    = '\033[38;5;220m'
    ORANGE  = '\033[38;5;208m'
    PURPLE  = '\033[38;5;135m'
    PINK    = '\033[38;5;213m'
    TEAL    = '\033[38;5;44m'
    LIME    = '\033[38;5;154m'
    SILVER  = '\033[38;5;250m'
    BROWN   = '\033[38;5;130m'
    DARK_RED= '\033[38;5;124m'
    SKY     = '\033[38;5;117m'
    FIRE    = '\033[38;5;202m'
    ICE     = '\033[38;5;153m'
    POISON  = '\033[38;5;118m'
    SHADOW  = '\033[38;5;238m'

    BG_DARK  = '\033[48;5;234m'
    BG_PANEL = '\033[48;5;236m'
    BG_ACCENT= '\033[48;5;54m'


def colorize(text, *codes):
    return ''.join(codes) + text + C.RESET


def gradient_text(text, colors):
    """Apply a gradient of colors character by character."""
    result = ''
    n = len(colors)
    for i, ch in enumerate(text):
        color = colors[i % n]
        result += color + ch
    return result + C.RESET


def health_color(current, maximum):
    """Return color based on health percentage."""
    pct = current / maximum if maximum > 0 else 0
    if pct > 0.6:
        return C.BGREEN
    elif pct > 0.3:
        return C.BYELLOW
    else:
        return C.BRED


def mana_color(current, maximum):
    pct = current / maximum if maximum > 0 else 0
    if pct > 0.5:
        return C.BCYAN
    elif pct > 0.25:
        return C.BBLUE
    else:
        return C.PURPLE


def exp_color(current, maximum):
    pct = current / maximum if maximum > 0 else 0
    if pct > 0.75:
        return C.GOLD
    elif pct > 0.4:
        return C.YELLOW
    else:
        return C.SILVER


def bar(current, maximum, length=20, filled='█', empty='░',
        fill_color=C.BGREEN, empty_color=C.SHADOW):
    """Render a colored progress bar."""
    pct = max(0, min(1, current / maximum)) if maximum > 0 else 0
    filled_len = round(pct * length)
    empty_len = length - filled_len
    return (fill_color + filled * filled_len +
            empty_color + empty * empty_len + C.RESET)
