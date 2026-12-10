#!/usr/bin/env python3
"""Generate the CB Monitor theme for OpenCode (1.18 flat theme format).

One file holds both looks: "light" = CB day, "dark" = CB night. OpenCode picks
the mode from the terminal background, so it follows the Konsole profile.
Writes opencode/cb-monitor.json next to this folder.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "opencode" / "cb-monitor.json"

DAY = dict(screen="#eef0ec", panel="#e2e5e0", element="#d9dcd7", menu="#f4f5f2",
           ink="#121314", ink2="#4a4d50", rule="#9a9d9f", alert="#c4283a",
           add_bg="#d9dcd7", add_hl="#c9ccce", rem_bg="#f1dfe1", rem_hl="#e8c6cb")
NIGHT = dict(screen="#16181b", panel="#1d2023", element="#22252a", menu="#0f1011",
             ink="#e6e8e4", ink2="#9a9d9f", rule="#5b5f63", alert="#ff5a6a",
             add_bg="#2a2d31", add_hl="#3a3e43", rem_bg="#33191d", rem_hl="#4a2228")

# theme key -> token name. Monochrome: hierarchy comes from ink / ink2 / rule;
# alert red is kept for errors and removed lines only.
KEYS = {
    "primary": "ink", "secondary": "ink2", "accent": "ink",
    "error": "alert", "warning": "ink", "success": "ink", "info": "ink2",
    "text": "ink", "textMuted": "ink2", "selectedListItemText": "screen",
    "background": "screen", "backgroundPanel": "panel",
    "backgroundElement": "element", "backgroundMenu": "menu",
    "border": "rule", "borderActive": "ink", "borderSubtle": "element",
    "diffAdded": "ink", "diffRemoved": "alert", "diffContext": "ink2",
    "diffHunkHeader": "ink2", "diffHighlightAdded": "ink", "diffHighlightRemoved": "alert",
    "diffAddedBg": "add_bg", "diffRemovedBg": "rem_bg", "diffContextBg": "panel",
    "diffLineNumber": "rule", "diffAddedLineNumberBg": "add_hl", "diffRemovedLineNumberBg": "rem_hl",
    "markdownText": "ink", "markdownHeading": "ink", "markdownLink": "ink",
    "markdownLinkText": "ink2", "markdownCode": "ink", "markdownBlockQuote": "ink2",
    "markdownEmph": "ink", "markdownStrong": "ink", "markdownHorizontalRule": "rule",
    "markdownListItem": "ink2", "markdownListEnumeration": "ink2", "markdownImage": "ink",
    "markdownImageText": "ink2", "markdownCodeBlock": "ink",
    "syntaxComment": "rule", "syntaxKeyword": "ink", "syntaxFunction": "ink",
    "syntaxVariable": "ink", "syntaxString": "ink2", "syntaxNumber": "ink2",
    "syntaxType": "ink", "syntaxOperator": "ink2", "syntaxPunctuation": "rule",
}

defs = {}
for prefix, t in (("day", DAY), ("night", NIGHT)):
    for k, v in t.items():
        defs[f"{prefix}_{k}"] = v

theme = {key: {"dark": f"night_{tok}", "light": f"day_{tok}"} for key, tok in KEYS.items()}
doc = {"$schema": "https://opencode.ai/theme.json", "defs": defs, "theme": theme}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(doc, indent=2) + "\n")
print(f"wrote {OUT} ({len(KEYS)} keys)")
