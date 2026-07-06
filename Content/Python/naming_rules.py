"""
UE5 Naming Convention Rules Persistence
Handles saving and loading the naming checker's convention rules
to/from a local JSON file, so rules persist between editor sessions.
"""

import unreal
import json
from pathlib import Path

rules_file_path = Path(unreal.Paths.project_content_dir()) / "Python" / "naming_rules.json"

def save_rules(asset_types, expected_prefixes):
    """
    Saves the current convention rules to naming_rules.json.

    :param asset_types: (list[str]) e.g ["StaticMesh", "Material"]
    :param expected_prefixes: (list[str]) e.g ["SM_", "M_"] - matching prefixes, same order/length

    :return: (bool) True if saved successfully, False otherwise.
    """

    if len(asset_types) != len(expected_prefixes):
        print("ERROR: asset_types and expected_prefixes length mismatch")
        return False

    rules_dict = dict(zip(asset_types, expected_prefixes))

    try:
        rules_file_path.write_text(json.dumps(rules_dict, indent=2))
        return True
    except Exception as e:
        print(f"ERROR saving rules: {e}")
        return False


# Fallback defaults used if the rules file doesn't exist yet or fails to read —
# ensures the tool always opens with a working ruleset, never broken or empty
DEFAULT_RULES = {
    "StaticMesh": "SM_",
    "SkeletalMesh": "SK_",
    "Material": "M_",
    "MaterialInstanceConstant": "MI_",
    "Texture2D": "T_",
    "Blueprint": "BP_"
}


def load_rules():
    """
    Loads convention rules from naming_rules.json.
    If the file doesn't exist or can't be read, returns DEFAULT_RULES
    instead so the tool always has a working ruleset.

    :return: asset_types: list[str], expected_prefixes: list[str]
    """
    if rules_file_path.exists():
        try:
            rules_dict = json.loads(rules_file_path.read_text())
            return list(rules_dict.keys()), list(rules_dict.values())
        except Exception as e:
            print(f"ERROR loading rules, using defaults: {e}")
            return list(DEFAULT_RULES.keys()), list(DEFAULT_RULES.values())
    else:
        print("No rules file found — creating one with default rules")
        save_rules(list(DEFAULT_RULES.keys()), list(DEFAULT_RULES.values()))
        return list(DEFAULT_RULES.keys()), list(DEFAULT_RULES.values())
