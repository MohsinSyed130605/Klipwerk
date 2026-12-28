"""Download history view panel."""

from __future__ import annotations

from tkinter import messagebox
from typing import Callable

import customtkinter as ctk

from ui.theme import (
    BG_ELEVATED,
    BG_HOVER,
    BORDER_COLOR,
    BORDER_STRONG,
    CLAY_CARD_BG,
    CLAY_CARD_BORDER,
    FONT_MONO,
    FONT_UI,
    RADIUS_BUTTON,
    STATUS_FAILED,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)
from ui.icons import get_icon


def _fmt_bytes(b: int) -> str:
    if not b or b <= 0:
        return "—"
    if b < 1024:
        return f"{b} B"
    if b < 1_048_576:
        return f"{b / 1024:.0f} KB"
    if b < 1_073_741_824:
        return f"{b / 1_048_576:.1f} MB"
    return f"{b / 1_073_741_824:.2f} GB"


class HistoryPanel(ctk.CTkFrame):
    """Scrollable list of completed downloads with open/reveal/re-download actions."""

    def __init__(
        self,
        parent,
        *,
        on_open_file: Callable[[str], None],
        on_open_folder: Callable[[str], None],
        on_redownload: Callable[[dict], None],
        on_clear: Callable[[], None],
        **kwargs,
    ):
        super().__init__(
            parent,
            corner_radius=0,
            fg_color="transparent",
            border_width=0,
            **kwargs,
        )
        self._on_open_file = on_open_file
        self._on_open_folder = on_open_folder
        self._on_redownload = on_redownload
        self._on_clear = on_clear
        self._records: list[dict] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()

    def _build(self) -> None:
        hdr = ctk.CTkFrame(self, height=32, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=6, pady=(0, 4))
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            hdr,
            text="History",
            font=ctk.CTkFont(family=FONT_UI, size=15, weight="bold"),
            text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, sticky="w")

        self._count_lbl = ctk.CTkLabel(
            hdr,
            text="0 items",
            font=ctk.CTkFont(family=FONT_MONO, size=11),
            text_color=TEXT_MUTED,
        )
        self._count_lbl.grid(row=0, column=1, sticky="w", padx=(8, 0))

        self._clear_btn = ctk.CTkButton(
            hdr,
            text=" Clear history",
            image=get_icon("trash", size=14, color=STATUS_FAILED),
            compound="left",
            width=116,
            height=28,
            corner_radius=RADIUS_BUTTON,
            font=ctk.CTkFont(family=FONT_UI, size=12),
            fg_color=BG_ELEVATED,
            hover_color="#3B2225",
            border_width=1,
            border_color=BORDER_STRONG,
            text_color=STATUS_FAILED,
            command=self._confirm_clear,
        )
        self._clear_btn.grid(row=0, column=2, sticky="e")

        ctk.CTkFrame(self, height=1, fg_color=BORDER_COLOR).grid(
            row=1, column=0, sticky="ew", padx=6, pady=(0, 6)
        )

        self._scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._scroll.grid(row=2, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        self._empty_lbl = ctk.CTkLabel(
            self._scroll,
            text="No completed downloads yet.",
            font=ctk.CTkFont(family=FONT_UI, size=12),
            text_color=TEXT_MUTED,
            anchor="w",
        )
        self._empty_lbl.grid(row=0, column=0, sticky="w", padx=10, pady=20)

    def _confirm_clear(self) -> None:
        if not self._records:
            return
        if messagebox.askyesno(
            "Clear History",
            "Are you sure you want to clear all download history?",
            parent=self,
        ):
            self._on_clear()

    def set_records(self, records: list[dict]) -> None:
        self._records = list(records)
        for child in list(self._scroll.winfo_children()):
            if child is not self._empty_lbl:
                child.destroy()

        n = len(self._records)
        self._count_lbl.configure(text=f"{n} item{'s' if n != 1 else ''}")

        if not self._records:
            self._empty_lbl.grid(row=0, column=0, sticky="w", padx=10, pady=20)
            return

        self._empty_lbl.grid_remove()

        for idx, rec in enumerate(self._records):
            row = ctk.CTkFrame(
                self._scroll,
                corner_radius=6,
                fg_color=CLAY_CARD_BG,
                border_width=1,
                border_color=CLAY_CARD_BORDER,
            )
            row.grid(row=idx, column=0, sticky="ew", padx=6, pady=4)
            row.grid_columnconfigure(0, weight=1)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=0, sticky="ew", padx=12, pady=8)

            title = str(rec.get("title") or rec.get("url") or "Video")
            disp = title[:70] + "…" if len(title) > 72 else title
            ctk.CTkLabel(
                info,
                text=disp,
                font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
                text_color=TEXT_PRIMARY,
                anchor="w",
            ).pack(anchor="w")

            date_str = str(rec.get("completed_at", ""))[:19].replace("T", " ")
            q_str = str(rec.get("quality") or "Best")
            f_str = str(rec.get("format") or "")
            sz_str = _fmt_bytes(int(rec.get("size_bytes") or 0))
            meta_line = "  ·  ".join(p for p in [date_str, f"{q_str} {f_str}".strip(), sz_str] if p)
            ctk.CTkLabel(
                info,
                text=meta_line,
                font=ctk.CTkFont(family=FONT_MONO, size=10),
                text_color=TEXT_MUTED,
                anchor="w",
            ).pack(anchor="w", pady=(2, 0))

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=1, sticky="e", padx=(0, 10), pady=8)

            fp = str(rec.get("filepath", ""))
            ctk.CTkButton(
                actions,
                text="Open file",
                width=76,
                height=26,
                corner_radius=RADIUS_BUTTON,
                font=ctk.CTkFont(family=FONT_UI, size=11),
                fg_color=BG_ELEVATED,
                hover_color=BG_HOVER,
                border_width=1,
                border_color=BORDER_STRONG,
                text_color=TEXT_SECONDARY,
                command=lambda p=fp: self._on_open_file(p),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                actions,
                text="Folder",
                width=60,
                height=26,
                corner_radius=RADIUS_BUTTON,
                font=ctk.CTkFont(family=FONT_UI, size=11),
                fg_color=BG_ELEVATED,
                hover_color=BG_HOVER,
                border_width=1,
                border_color=BORDER_STRONG,
                text_color=TEXT_SECONDARY,
                command=lambda p=fp: self._on_open_folder(p),
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                actions,
                text="Re-download",
                width=92,
                height=26,
                corner_radius=RADIUS_BUTTON,
                font=ctk.CTkFont(family=FONT_UI, size=11),
                fg_color=BG_ELEVATED,
                hover_color=BG_HOVER,
                border_width=1,
                border_color=BORDER_STRONG,
                text_color=TEXT_PRIMARY,
                command=lambda r=rec: self._on_redownload(r),
            ).pack(side="left")
