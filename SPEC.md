# UE5 Naming Convention Checker: Tool Specification

**Version:** 2.0
**Engine:** Unreal Engine 5.7
**Type:** Editor Utility Widget (EUW)
**Author:** Adewale Abdulkabir
**Status:** Pre-build spec, approved for development

---

## Context

Version 1 of this tool (naming check + auto-fix) is complete and documented
separately. This spec covers the v2 upgrade: making the convention rules
persistent, editable, and easier to configure through a dropdown-driven UI
instead of hardcoded values or free-text entry.

---

## Problem Statement

The original tool hardcoded its naming convention map directly in Blueprint.
Any studio wanting different conventions had to edit the Blueprint graph
itself, not realistic for an artist, and risky to hand to a non-technical
user. A first attempt at fixing this with free-text rule entry solved
editability but introduced a worse problem: rules only lived in memory for
that editor session and were silently lost every time Unreal was closed.

---

## Two Distinct Data Sets

This is the core design decision behind the whole upgrade, and the source
of most of the confusion when first thinking through it, so it's worth
stating explicitly and permanently in this spec.

### List A: Asset Type Catalog (reference data, static, hardcoded)
A fixed list of UE5 asset types paired with their commonly accepted default
prefix, used only to populate the dropdown and auto-suggest a starting
prefix. This never changes per-project, is never edited by the user, and
is never saved to or loaded from disk. It lives entirely in Blueprint as a
Map variable (`DefaultPrefixMap`).

### List B: Active Convention Rules (live data, editable, persistent)
The actual rules the checker applies right now. The `AssetTypes` and
`ExpectedPrefixes` arrays. This is what gets displayed in the Rules list,
what gets checked against every asset, and what gets saved to and loaded
from `naming_rules.json`. Selecting an option from List A and clicking
Add Rule creates or updates an entry in List B, the two lists never share
storage, only a one-way suggestion flow (A > B on Add).

---

## Persistence

**Storage format:** JSON file at `Content/Python/naming_rules.json`

**Shipped state:** The file ships with sensible defaults already populated
(SM_, M_, MI_, T_, BP_, etc.) so the tool works immediately on a fresh
install with zero setup required.

**Load:** On `Event Construct`, Blueprint calls a Python function that
reads `naming_rules.json` and returns its contents, which populate the
`AssetTypes` / `ExpectedPrefixes` arrays. `RefreshRulesList` then displays
whatever was loaded as the current active rules.

**Save:** Every time a rule is added, updated, or removed, Blueprint calls
a Python function that writes the current `AssetTypes` / `ExpectedPrefixes`
arrays back to `naming_rules.json`. This is automatic, there is no manual
"Save Rules" button, since saves only happen on discrete button clicks,
not continuously, so there is no performance concern.

**Why a small Python exception in an otherwise Blueprint-only tool:**
Blueprint's native file I/O nodes are awkward for structured data. Python's
`json` module does this in a few lines. This mirrors how real studio tools
mix Blueprint UI with small Python utility calls for disk I/O and
serialization specifically, the rule-editing logic itself stays entirely
in Blueprint; Python's only job here is reading and writing one file.

---

## Duplicate Rule Handling

An asset type may only have one active prefix rule at a time. Before
adding a new rule, Add Rule checks whether the selected asset type already
exists in `AssetTypes`:

- **If it exists** The existing entry's prefix is updated in place,
  not duplicated. The displayed row updates to reflect the new prefix,
  and the change is saved to `naming_rules.json` immediately.
- **If it does not exist** A new entry is appended to both arrays,
  displayed as a new row, and saved.

This prevents a state where two rows both claim to govern the same asset
type with different prefixes, which would make the check logic
ambiguous, since a lookup would only ever return the first match and
silently ignore the second.

---

## V1 UI (Before This Upgrade)

This is what the tool's interface looked like prior to this spec, shown
here so the additions below are clear in context rather than assumed.

```
┌──────────────────────────────────────────────────────┐
│  Naming Convention Checker                           │
├──────────────────────────────────────────────────────┤
│  Path: [/Game/ ▼]              [Use Selected Folder]  │
├──────────────────────────────────────────────────────┤
│              [Run Check]      [Fix Failed Assets]     │
├──────────────────────────────────────────────────────┤
│  PASS → SM_Rock | StaticMesh | /Game/Meshes/SM_Rock   │
│  FAIL → Rock_02 | StaticMesh | expected SM_           │
│  PASS → M_Wood  | Material   | /Game/Materials/M_Wood │
│  ...                                                  │
├──────────────────────────────────────────────────────┤
│  Total Assets Checked: 12                             │
└──────────────────────────────────────────────────────┘
```

At this stage, the convention map (`AssetTypes` / `ExpectedPrefixes`) was
a **hardcoded pair of arrays set directly in the Blueprint editor**. There
was no way for an artist to view, add, or change a rule without opening
the Blueprint graph itself. Everything else, folder selection, the
check, colour-coded PASS/FAIL results, and auto-fix, already worked as
intended and is unchanged by this upgrade.

This spec covers the addition of a Convention Rules section (below),
turning that hardcoded pair of arrays into something artists can see,
edit, and trust will still be there the next time they open the tool.

---

## UI Additions (New in v2)

```
CONVENTION RULES
┌──────────────────────────────────────────────────────┐
│  Asset Type: [SkeletalMesh ▼]   Prefix: [SK_______]  │
│                                          [Add Rule]   │
├──────────────────────────────────────────────────────┤
│  StaticMesh              → SM_                  [✕]  │
│  SkeletalMesh             → SK_                  [✕]  │
│  Material                → M_                   [✕]  │
│  MaterialInstanceConstant → MI_                  [✕]  │
│  Texture2D                → T_                   [✕]  │
│  Blueprint                 → BP_                  [✕]  │
└──────────────────────────────────────────────────────┘
```

- **Asset Type dropdown** Populated from the hardcoded catalog (List A).
  Selecting an option auto-fills the Prefix field with that type's default
  suggestion.
- **Prefix field** Editable text box, pre-filled but not locked, so a
  studio can deviate from the suggested default deliberately.
- **Add Rule button** Validates both fields are non-empty, then adds or
  updates the entry in List B, refreshes the display, and triggers a save.
- **Rules list** One row per active rule (List B), each with a small ✕
  button to remove that specific rule. Removing a rule updates the display
  and triggers a save immediately.

---

## Asset Type Catalog (List A): Initial Set

| Asset Type | Default Prefix |
|---|---|
| StaticMesh | SM_ |
| SkeletalMesh | SK_ |
| Material | M_ |
| MaterialInstanceConstant | MI_ |
| Texture2D | T_ |
| Blueprint | BP_ |
| AnimSequence | A_ |
| AnimBlueprint | ABP_ |
| NiagaraSystem | NS_ |
| SoundCue | SC_ |
| LevelSequence | LS_ |
| DataTable | DT_ |
| PhysicsAsset | PHYS_ |
| BlendSpace | BS_ |
| Skeleton | SKEL_ |

This list is a starting catalog, not exhaustive, extendable later by
adding more entries to `DefaultPrefixMap` directly in Blueprint.

---

## Python Functions Required

```
load_rules() -> dict
    Reads naming_rules.json, returns {asset_type: prefix} pairs.
    If the file is missing or unreadable, returns a hardcoded
    fallback default set so the tool never fails to open.

save_rules(rules_dict) -> bool
    Writes the given {asset_type: prefix} pairs to naming_rules.json.
    Returns True on success, False on failure (e.g. disk permissions).
```

Both functions are called via `Execute Python Script` nodes with the
rules data passed as input/output pins, following the same pattern
already used in the Optimization Auditor.

---

## Out of Scope (v2)

- Multiple named rule presets (e.g. "Games Preset" vs "Archviz Preset"), only one active ruleset at a time for now
- Importing/exporting the rules file to share between projects, the file
  can be manually copied between projects, but no in-tool import/export UI
- Validating that a typed prefix follows any particular format (e.g.
  must end in underscore), the tool trusts what the artist enters

---

## Success Criteria

- [x] Closing and reopening Unreal preserves all previously added or
  edited rules with no manual save step required
- [x] Adding a rule for an asset type that already exists updates it in
  place rather than creating a duplicate
- [x] The dropdown correctly auto-fills a sensible default prefix per type
- [x] A fresh project with no existing naming_rules.json still opens
  correctly with sensible default rules already active
