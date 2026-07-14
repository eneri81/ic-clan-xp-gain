import json
import os

CONFIG_FILE = "clan_config.json"
HISTORY_FILE = "clan_history.json"

# XP thresholds per level (index 0 = level 1)
XP_TABLE = [
    0, 75, 151, 227, 303, 380, 531, 683, 836, 988,
    1141, 1294, 1447, 1751, 2054, 2358, 2663, 2967, 3272, 3577,
    4182, 4788, 5393, 5999, 6606, 7212, 7819, 9026, 10233, 11441,
    12648, 13856, 15065, 16273, 18682, 21091, 23500, 25910, 28319, 30729,
    33140, 37950, 42761, 47572, 52383, 57195, 62006, 66818, 76431, 86043,
    95656, 105269, 114882, 124496, 134109, 153323, 172538, 191752, 210967, 230182,
    249397, 268613, 307028, 345444, 383861, 422277, 460694, 499111, 537528, 614346,
    691163, 767981, 844800, 921618, 998437, 1075256, 1228875, 1382495, 1536114, 1689734,
    1843355, 1996975, 2150596, 2457817, 2765038, 3072260, 3379481, 3686703, 3993926, 4301148,
    4915571, 5529994, 6144417, 6758841, 7373264, 7987688, 8602113, 9830937, 11059762, 12288587,
    13517412, 14746238, 15975063, 17203889, 19661516, 22119142, 24576769, 27034396, 29492023, 31949651,
    34407278, 39322506, 44237735, 49152963, 54068192, 58983421, 63898650, 68813880, 78644309, 88474739
]

DEFAULT_GUILD_CONFIG = {
    "clan_name": "NightBranch",
    "hours": 24,
    "weekly_day": 6,       # 0=Mon, 6=Sun
    "weekly_hour": 20,     # 8 PM
    "weekly_minute": 0,
    "channel_id": None
}

# --- Skill Categories ---

COMBAT_SKILLS = ["Archery", "Defence", "Exterminating", "Health", "Magic", "Rigour", "Strength"]

ALL_SKILLS = [
    "Agility", "Archery", "Brewing", "Carpentry", "Cooking", "Crafting",
    "Defence", "Enchanting", "Exterminating", "Farming", "Fishing",
    "Foraging", "Health", "Invocation", "Magic", "Mining", "Plundering",
    "Rigour", "Smithing", "Strength", "Woodcutting"
]

SKILLING_SKILLS = [s for s in ALL_SKILLS if s not in COMBAT_SKILLS]

def xp_to_level(xp: float) -> int:
    """Convert cumulative XP to a level."""
    level = 1
    for i, threshold in enumerate(XP_TABLE):
        if xp >= threshold:
            level = i + 1
        else:
            break
    return level


def load_json(filepath: str) -> dict:
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return {}


def save_json(filepath: str, data: dict):
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def get_guild_config(guild_id: str) -> dict:
    config = load_json(CONFIG_FILE)
    return config.get(guild_id, DEFAULT_GUILD_CONFIG.copy())


def save_guild_config(guild_id: str, guild_config: dict):
    config = load_json(CONFIG_FILE)
    config[guild_id] = guild_config
    save_json(CONFIG_FILE, config)

