from __future__ import annotations

import json
import os
from typing import Any

from aqt import gui_hooks, mw
from aqt.editor import Editor

ADDON_DIR = os.path.dirname(os.path.abspath(__file__))

DEFAULT_CONFIG: dict[str, Any] = {
    "class_name": "highlight",
    "shortcut": "Ctrl+Shift+H",
}


def _get_config() -> dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    if mw is not None and mw.addonManager is not None:
        loaded = mw.addonManager.getConfig(__name__)
        if isinstance(loaded, dict):
            cfg.update(loaded)
    return cfg


def toggle_highlight(editor: Editor) -> None:
    cls = str(_get_config().get("class_name", "highlight")).strip() or "highlight"
    cls_json = json.dumps(cls)
    js = f"""
    (function() {{
        const cls = {cls_json};
        let root = document;
        let active = document.activeElement;
        while (active && active.shadowRoot) {{
            root = active.shadowRoot;
            if (root.activeElement) active = root.activeElement;
            else break;
        }}
        const sel = (root.getSelection ? root.getSelection() : null) || window.getSelection();
        if (!sel || sel.rangeCount === 0 || sel.isCollapsed) {{
            if (typeof wrap === "function") {{
                wrap('<span class="' + cls + '">', '</span>');
            }}
            return;
        }}

        const range = sel.getRangeAt(0);
        let node = range.commonAncestorContainer;
        if (node.nodeType === Node.TEXT_NODE) node = node.parentElement;

        const existing = node && node.closest ? node.closest("span." + CSS.escape(cls)) : null;
        if (existing) {{
            const parent = existing.parentNode;
            while (existing.firstChild) parent.insertBefore(existing.firstChild, existing);
            parent.removeChild(existing);
            parent.normalize();
        }} else {{
            const span = document.createElement("span");
            span.className = cls;
            try {{
                range.surroundContents(span);
            }} catch (e) {{
                const frag = range.extractContents();
                span.appendChild(frag);
                range.insertNode(span);
            }}
            sel.removeAllRanges();
            const newRange = document.createRange();
            newRange.selectNodeContents(span);
            sel.addRange(newRange);
        }}
        if (active) {{
            active.dispatchEvent(new Event("input", {{ bubbles: true }}));
        }}
    }})();
    """
    editor.web.eval(js)


def add_highlight_button(buttons: list[str], editor: Editor) -> None:
    cfg = _get_config()
    cls = str(cfg.get("class_name", "highlight")).strip() or "highlight"
    shortcut = str(cfg.get("shortcut", "")).strip()

    btn = editor.addButton(
        icon=None,
        cmd="wrapHighlightClass",
        func=toggle_highlight,
        tip=f"Wrap selection in .{cls}" + (f" ({shortcut})" if shortcut else ""),
        keys=shortcut or None,
        label='<span style="font-weight:700;color:#fd5c5c;background:#171717;padding:1px 5px;border-radius:4px;">H</span>',
    )
    buttons.append(btn)


gui_hooks.editor_did_init_buttons.append(add_highlight_button)
