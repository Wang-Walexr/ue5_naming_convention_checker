# UE5 Naming Convention Checker

**Status:** Complete

An Editor Utility Widget for Unreal Engine 5.7 that scans your Content
Browser for assets violating naming conventions and auto-fixes them in
one click. Rules are fully editable from the tool's UI and persist
between editor sessions.

See [SPEC.md](SPEC.md) for the full design specification behind the
v2 upgrade, persistence, the asset-type dropdown, and duplicate rule
handling.

## Problem

Artists on production teams name assets inconsistently, missing
prefixes, wrong conventions, typos. Catching these late causes broken
references and wasted pipeline time. A studio's naming conventions also
vary, a tool that hardcodes one fixed convention isn't usable across
different teams or projects.

## Solution

A zero-dependency editor tool that:
- Scans any Content Browser folder
- Checks assets against a fully editable convention map
- Shows colour-coded PASS/FAIL results
- Auto-renames failing assets in one click
- Lets artists add, update, or remove naming rules directly from the
  tool's UI, with a dropdown of common UE5 asset types that auto-suggests
  a sensible default prefix
- Saves rule changes automatically to a local JSON file, so a studio's
  conventions persist across editor restarts with zero manual setup

## Demo

[Watch the v2 walkthrough](https://www.youtube.com/watch?v=8dDa3FCXo6w) —
dropdown-driven rule creation with auto-suggested prefixes, duplicate
handling (updating an existing rule instead of creating a conflicting
one), removing a rule, and persistence confirmed across a full editor
restart.

## Default Convention Rules

Ships with these defaults out of the box, fully editable from the tool:

| Asset Type | Expected Prefix |
|---|---|
| StaticMesh | SM_ |
| SkeletalMesh | SK_ |
| Material | M_ |
| MaterialInstanceConstant | MI_ |
| Texture2D | T_ |
| Blueprint | BP_ |

## Current Progress

- [x] Naming check with colour-coded PASS/FAIL results (v1)
- [x] Auto-fix for failing assets (v1)
- [x] Content Browser folder selection (v1)
- [x] Persistent rules file (load/save via Python)
- [x] Asset type dropdown with auto-suggested default prefix
- [x] Add/Update/Remove rule UI
- [x] Demo video (v2)

## Installation

### Option 1: Migrate (Recommended)
1. Open this project in Unreal Engine 5.7
2. In the Content Browser, locate `EUW_NamingChecker`
3. Right click > Asset Actions > Migrate
4. Select your project's Content folder as the destination
5. Unreal will copy the tool and all dependencies automatically

### Option 2: Manual Copy
1. Copy the `Content/NamingChecker/` folder from this repo into your
   project's Content folder
2. Reopen your project in Unreal
3. Right click `EUW_NamingChecker` > Run Editor Utility Widget

## Requirements
- Unreal Engine 5.7+
- Python Editor Script Plugin enabled
- Editor Scripting Utilities plugin enabled

## Built With
- Unreal Engine 5.7
- Blueprint
- Python (used narrowly, for JSON file read/write only, see SPEC.md
  for why the rest of the tool stays Blueprint-native)

## Key Technical Decisions

- Asset Registry used for non-destructive scanning
- Parallel arrays track asset paths and types for the fix pass
- Folder selection reads live Content Browser selection, with automatic
  path correction for UE5.7's `All/` prefix quirk
- Two separate data sets: a static, hardcoded asset-type catalog for the
  dropdown, and a persistent, editable ruleset that's actually checked
  against, kept deliberately separate to avoid ambiguity between
  "suggested defaults" and "what's actually active"
- Adding a rule for an asset type that already exists updates it in
  place instead of creating a duplicate, since duplicate rules for the
  same type would make lookup logic ambiguous

## Screenshot
![Naming Convention Checker Preview](preview.png)
![Scan Result](preview2.png)
