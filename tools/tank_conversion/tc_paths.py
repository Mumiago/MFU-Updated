"""Paths, file lists and the MFU root guard for the tank conversion tool.
All mod paths are strings relative to the mod root, with forward slashes."""
import os
from pathlib import Path

MOD_ROOT = Path(os.environ.get("TC_MOD_ROOT") or Path(__file__).resolve().parents[2])

BACKUP_ROOT = Path("C:/Users/adamg/Documents/hoi4-mod-backups/tank_conversion")
SNAPSHOT_ROOT = BACKUP_ROOT / "pristine"
DATASET_DIR = BACKUP_ROOT / "dataset"
APPLY_DIR = BACKUP_ROOT / "apply"

SOURCE_DIRS = (
    "common/units", "common/technologies", "common/special_projects", "common/ai_equipment",
    "common/scripted_effects", "common/national_focus", "common/decisions", "history", "events",
)

MODULE_FILES = (
    "common/units/equipment/modules/00_tank_modules.txt",
    "common/units/equipment/modules/zzz_oak_vickers_modules.txt",
)
CHASSIS_FILE = "common/units/equipment/tank_chassis.txt"
LOC_FILE = "localisation/english/tank_modules_l_english.yml"
GFX_FILES = {
    "main": "interface/tank_modules_icons.gfx",
    "vickers": "interface/zzz_oak_vickers_modules.gfx",
}
ASSET_FILES = (GFX_FILES["main"], GFX_FILES["vickers"], LOC_FILE)
# Read only (ruling of 2026-12-03): the one file holding EQ_MOD_CAT_tank_very_heavy_main_armament_TITLE.
TITLE_SOURCE_FILE = "localisation/english/equipment_l_english.yml"

_TECH_TAGS = ("BUL", "CAN", "FRA", "GER", "HUN", "ITA", "JAP", "POL", "ROM", "SLO", "SOV", "UK", "USA")
TECH_FILES = tuple(
    ["common/technologies/NSB_%s_armor.txt" % tag for tag in _TECH_TAGS]
    + ["common/technologies/NSB_armor.txt", "common/technologies/Tank_modules.txt",
       "common/technologies/zzz_oak_vickers_hidden_techs.txt"]
)

# Designs on a light 1934 chassis that name tank_light_casemate_turret (spec 12.6.1).
LIGHT_SITE_FILES = (
    "history/countries/ITA - Italy.txt",
    "history/countries/POL - Poland.txt",
    "history/countries/SOV - Soviet union.txt",
    "common/national_focus/spain.txt",
)

# Files the apply step may change (not the .gui, not docs/, not tools/).
ALLOWED_PATHS = frozenset(MODULE_FILES + (CHASSIS_FILE, LOC_FILE) + TECH_FILES + tuple(GFX_FILES.values())
                          + LIGHT_SITE_FILES)


def assert_mfu_root(root):
    """Refuse any folder that is not named MFU-Updated (Hearts of Oak 2 - Updated must never be touched)."""
    if Path(root).name != "MFU-Updated":
        raise ValueError("not the MFU-Updated folder: %s" % (root,))


def ensure_dir(p):
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p
