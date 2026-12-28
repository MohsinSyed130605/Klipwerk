"""Playlist item picker dialog."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from ui.theme import (
    ACCENT_PRIMARY,
    BG_CANVAS,
    BORDER_WIDTH_CARD,
    BORDER_WIDTH_SUB,
    CLAY_CARD_BG,
    CLAY_CARD_BORDER,
    CLAY_INPUT_BG,
    CLAY_INPUT_BORDER,
    CLAY_NEUTRAL,
    CLAY_PRIMARY,
    FONT_MONO,
    FONT_UI,
    RADIUS_BUTTON,
    RADIUS_CARD,
    RADIUS_PILL,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)
from ui.icons import get_icon


def _fmt_duration(seconds) -> str:
    try:
        total = int(seconds)
    except (TypeError, ValueError):
        return ""
    if total <= 0:
        return ""
    mins, secs = divmod(total, 60)
    hours, mins = divmod(mins, 60)
    return f"{hours:02d}:{mins:02d}:{secs:02d}" if hours else f"{mins:02d}:{secs:02d}"


class PlaylistDialog(ctk.CTkToplevel):
    """Modal dialog letting the user pick which playlist items to queue."""

    def __init__(
        self,
        parent,
        *,
        playlist_title: str,
        entries: list[dict],
        on_confirm: Callable[[list[str]], None] | None = None,
    ):
        super().__init__(parent)
        self._playlist_title = playlist_title or "Playlist"
        self._entries = entries
        self._on_confirm = on_confirm
        self._vars: list[tuple[ctk.BooleanVar, str]] = []

        self.title("Select Playlist Items — Klipwerk")
        self.geometry("600x520")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.configure(fg_color=BG_CANVAS)

        self.update_idletasks()
        try:
            pw = parent.winfo_width()
            ph = parent.winfo_height()
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            x = px + (pw - 600) // 2
            y = py + (ph - 520) // 2
            self.geometry(f"600x520+{max(0, x)}+{max(0, y)}")
        except Exception:
            pass

        self._build_ui()

    def _build_ui(self) -> None:
        container = ctk.CTkFrame(
            self,
            corner_radius=RADIUS_CARD,
            fg_color=CLAY_CARD_BG,
            border_width=BORDER_WIDTH_CARD,
            border_color=CLAY_CARD_BORDER,
        )
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        header = ctk.CTkFrame(container, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(16, 8))

        ctk.CTkLabel(
            header,
            text=f" {self._playlist_title[:44]}",
            image=get_icon("stack", size=20, color=ACCENT_PRIMARY),
            compound="left",
            font=ctk.CTkFont(family=FONT_UI, size=16, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=f"{len(self._entries)} items found — select the videos to add to the queue:",
            font=ctk.CTkFont(family=FONT_UI, size=12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", pady=(2, 0))

        # Select all / Select none row
        sel_row = ctk.CTkFrame(container, fg_color="transparent")
        sel_row.pack(fill="x", padx=20, pady=(4, 6))

        ctk.CTkButton(
            sel_row,
            text="Select all",
            width=84,
            height=26,
            corner_radius=RADIUS_BUTTON,
            font=ctk.CTkFont(family=FONT_UI, size=11),
            fg_color=CLAY_NEUTRAL["fg_color"],
            hover_color=CLAY_NEUTRAL["hover_color"],
            border_color=CLAY_NEUTRAL["border_color"],
            border_width=1,
            text_color=CLAY_NEUTRAL["text_color"],
            command=lambda: self._set_all(True),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            sel_row,
            text="Select none",
            width=88,
            height=26,
            corner_radius=RADIUS_BUTTON,
            font=ctk.CTkFont(family=FONT_UI, size=11),
            fg_color=CLAY_NEUTRAL["fg_color"],
            hover_color=CLAY_NEUTRAL["hover_color"],
            border_color=CLAY_NEUTRAL["border_color"],
            border_width=1,
            text_color=CLAY_NEUTRAL["text_color"],
            command=lambda: self._set_all(False),
        ).pack(side="left")

        self._sel_count_lbl = ctk.CTkLabel(
            sel_row,
            text=f"{len(self._entries)} selected",
            font=ctk.CTkFont(family=FONT_MONO, size=11, weight="bold"),
            text_color=ACCENT_PRIMARY,
        )
        self._sel_count_lbl.pack(side="right")

        # Scrollable checklist
        scroll = ctk.CTkScrollableFrame(
            container,
            fg_color=CLAY_INPUT_BG,
            border_width=BORDER_WIDTH_SUB,
            border_color=CLAY_INPUT_BORDER,
            corner_radius=RADIUS_BUTTON,
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        scroll.grid_columnconfigure(0, weight=1)

        for idx, entry in enumerate(self._entries):
            url = entry.get("url", "")
            title = entry.get("title") or url
            dur = _fmt_duration(entry.get("duration"))
            var = ctk.BooleanVar(value=True)
            self._vars.append((var, url))

            row = ctk.CTkFrame(scroll, fg_color="transparent")
            row.grid(row=idx, column=0, sticky="ew", padx=6, pady=3)
            row.grid_columnconfigure(0, weight=1)

            disp = title[:58] + "…" if len(title) > 60 else title
            cb = ctk.CTkCheckBox(
                row,
                text=disp,
                variable=var,
                font=ctk.CTkFont(family=FONT_UI, size=12),
                text_color=TEXT_PRIMARY,
                fg_color=CLAY_PRIMARY["fg_color"],
                hover_color=CLAY_PRIMARY["hover_color"],
                border_color=CLAY_CARD_BORDER,
                corner_radius=4,
                command=self._update_selected_count,
            )
            cb.grid(row=0, column=0, sticky="w")

            if dur:
                ctk.CTkLabel(
                    row,
                    text=dur,
                    font=ctk.CTkFont(family=FONT_MONO, size=10),
                    text_color=TEXT_MUTED,
                ).grid(row=0, column=1, sticky="e", padx=(8, 4))

        # Action buttons
        btn_row = ctk.CTkFrame(container, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 16))

        ctk.CTkButton(
            btn_row,
            text="Cancel",
            width=90,
            height=34,
            corner_radius=RADIUS_PILL,
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
            fg_color=CLAY_NEUTRAL["fg_color"],
            hover_color=CLAY_NEUTRAL["hover_color"],
            border_color=CLAY_NEUTRAL["border_color"],
            border_width=CLAY_NEUTRAL["border_width"],
            text_color=CLAY_NEUTRAL["text_color"],
            command=self.destroy,
        ).pack(side="right", padx=(10, 0))

        self._confirm_btn = ctk.CTkButton(
            btn_row,
            text=f" Add {len(self._entries)} Selected",
            image=get_icon("plus-circle", size=16, color=CLAY_PRIMARY["text_color"]),
            compound="left",
            width=164,
            height=34,
            corner_radius=RADIUS_PILL,
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
            fg_color=CLAY_PRIMARY["fg_color"],
            hover_color=CLAY_PRIMARY["hover_color"],
            border_color=CLAY_PRIMARY["border_color"],
            border_width=CLAY_PRIMARY["border_width"],
            text_color=CLAY_PRIMARY["text_color"],
            command=self._do_confirm,
        )
        self._confirm_btn.pack(side="right")

    def _set_all(self, value: bool) -> None:
        for var, _ in self._vars:
            var.set(value)
        self._update_selected_count()

    def _update_selected_count(self) -> None:
        n = sum(1 for var, _ in self._vars if var.get())
        self._sel_count_lbl.configure(text=f"{n} selected")
        self._confirm_btn.configure(text=f" Add {n} Selected")

    def _do_confirm(self) -> None:
        selected = [url for var, url in self._vars if var.get() and url]
        if self._on_confirm:
            self._on_confirm(selected)
        self.destroy()
