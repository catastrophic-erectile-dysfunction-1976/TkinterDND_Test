"""
Drag & Drop File Picker
Requires: pip install tkinterdnd2
"""

import tkinter as tk
from tkinter import filedialog, font
import os

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

# ── Palette ────────────────────────────────────────────────────────────────────
BG        = "#0f0f13"
SURFACE   = "#1a1a24"
BORDER    = "#2e2e42"
ACCENT    = "#6c63ff"
ACCENT2   = "#a78bfa"
TEXT      = "#e8e6f0"
MUTED     = "#7a7890"
SUCCESS   = "#4ade80"
DANGER    = "#f87171"
HOVER_BG  = "#25253a"
DROP_HL   = "#6c63ff"


class FileDropApp:
    def __init__(self, root):
        self.root = root
        self.files: list[str] = []

        self._setup_window()
        self._build_ui()

        if DND_AVAILABLE:
            self._register_drop_target()

    # ── Window setup ───────────────────────────────────────────────────────────
    def _setup_window(self):
        self.root.title("Drop Zone")
        self.root.geometry("680x720")
        self.root.minsize(520, 560)
        self.root.configure(bg=BG)
        try:
            self.root.tk.call("tk", "scaling", 1.4)
        except Exception:
            pass

    # ── UI construction ────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title bar
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(28, 0))

        tk.Label(
            header, text="DROP ZONE", bg=BG, fg=ACCENT2,
            font=("Courier New", 11, "bold")
        ).pack(side="left")

        self.count_badge = tk.Label(
            header, text="0 files", bg=ACCENT, fg="white",
            font=("Courier New", 9, "bold"), padx=10, pady=3
        )
        self.count_badge.pack(side="right")

        # Drop area
        self.drop_frame = tk.Frame(
            self.root, bg=SURFACE, relief="flat", bd=0,
            highlightthickness=2, highlightbackground=BORDER,
            highlightcolor=DROP_HL, cursor="hand2"
        )
        self.drop_frame.pack(fill="x", padx=28, pady=20, ipady=8)

        drop_inner = tk.Frame(self.drop_frame, bg=SURFACE)
        drop_inner.pack(pady=32, padx=20)

        self.drop_icon = tk.Label(
            drop_inner, text="⬇", bg=SURFACE, fg=ACCENT,
            font=("Segoe UI Emoji", 36)
        )
        self.drop_icon.pack()

        self.drop_label = tk.Label(
            drop_inner,
            text="Drag & drop files here" if DND_AVAILABLE else "Click below to pick files",
            bg=SURFACE, fg=TEXT,
            font=("Georgia", 13, "italic")
        )
        self.drop_label.pack(pady=(8, 4))

        tk.Label(
            drop_inner, text="or", bg=SURFACE, fg=MUTED,
            font=("Courier New", 9)
        ).pack()

        btn_row = tk.Frame(drop_inner, bg=SURFACE)
        btn_row.pack(pady=(8, 0))

        self._make_button(btn_row, "＋ Add Files", self._pick_files, ACCENT).pack(side="left", padx=4)
        self._make_button(btn_row, "Clear All", self._clear_files, DANGER, outline=True).pack(side="left", padx=4)

        if not DND_AVAILABLE:
            tk.Label(
                drop_inner,
                text="⚠  Install tkinterdnd2 for drag-and-drop support",
                bg=SURFACE, fg="#f59e0b",
                font=("Courier New", 8)
            ).pack(pady=(10, 0))

        # Divider
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=28)

        # File list header
        list_header = tk.Frame(self.root, bg=BG)
        list_header.pack(fill="x", padx=28, pady=(14, 6))

        tk.Label(
            list_header, text="SELECTED FILES", bg=BG, fg=MUTED,
            font=("Courier New", 8, "bold")
        ).pack(side="left")

        self.summary_label = tk.Label(
            list_header, text="None yet", bg=BG, fg=MUTED,
            font=("Courier New", 8)
        )
        self.summary_label.pack(side="right")

        # Scrollable file list
        list_container = tk.Frame(self.root, bg=BG)
        list_container.pack(fill="both", expand=True, padx=28, pady=(0, 20))

        self.canvas = tk.Canvas(list_container, bg=BG, highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=BG)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1*(e.delta//120), "units"))

        # Empty state
        self.empty_label = tk.Label(
            self.scroll_frame, text="No files selected yet.\nDrag some in or click '＋ Add Files'.",
            bg=BG, fg=MUTED, font=("Georgia", 10, "italic"), justify="center"
        )
        self.empty_label.pack(pady=40)

    def _make_button(self, parent, text, cmd, color, outline=False):
        if outline:
            btn = tk.Label(
                parent, text=text, bg=BG, fg=color,
                font=("Courier New", 9, "bold"), padx=14, pady=6,
                relief="flat", bd=0, cursor="hand2",
                highlightthickness=1, highlightbackground=color,
                highlightcolor=color
            )
        else:
            btn = tk.Label(
                parent, text=text, bg=color, fg="white",
                font=("Courier New", 9, "bold"), padx=14, pady=6,
                relief="flat", bd=0, cursor="hand2"
            )
        btn.bind("<Button-1>", lambda e: cmd())
        btn.bind("<Enter>", lambda e: btn.configure(bg=HOVER_BG if outline else ACCENT2))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BG if outline else color))
        return btn

    # ── Drag & Drop ────────────────────────────────────────────────────────────
    def _register_drop_target(self):
        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind("<<Drop>>", self._on_drop)
        self.drop_frame.dnd_bind("<<DragEnter>>", self._on_drag_enter)
        self.drop_frame.dnd_bind("<<DragLeave>>", self._on_drag_leave)

    def _on_drag_enter(self, event):
        self.drop_frame.configure(highlightbackground=ACCENT, highlightcolor=ACCENT)
        self.drop_icon.configure(fg=ACCENT2)
        self.drop_label.configure(text="Release to add files →")

    def _on_drag_leave(self, event):
        self.drop_frame.configure(highlightbackground=BORDER)
        self.drop_icon.configure(fg=ACCENT)
        self.drop_label.configure(text="Drag & drop files here")

    def _on_drop(self, event):
        self._on_drag_leave(None)
        raw = event.data.strip()

        # tkinterdnd2 returns paths wrapped in {} if they contain spaces
        paths = []
        if raw.startswith("{"):
            import re
            paths = re.findall(r"\{([^}]+)\}", raw)
            remainder = re.sub(r"\{[^}]+\}", "", raw).split()
            paths += remainder
        else:
            paths = raw.split()

        added = 0
        for p in paths:
            p = p.strip()
            if p and p not in self.files:
                self.files.append(p)
                added += 1

        if added:
            self._refresh_list()

    # ── File picker ────────────────────────────────────────────────────────────
    def _pick_files(self):
        chosen = filedialog.askopenfilenames(title="Select files")
        added = 0
        for p in chosen:
            if p not in self.files:
                self.files.append(p)
                added += 1
        if added:
            self._refresh_list()

    def _clear_files(self):
        self.files.clear()
        self._refresh_list()

    def _remove_file(self, path):
        if path in self.files:
            self.files.remove(path)
            self._refresh_list()

    # ── List rendering ─────────────────────────────────────────────────────────
    def _refresh_list(self):
        # Update badge
        n = len(self.files)
        self.count_badge.configure(text=f"{n} file{'s' if n != 1 else ''}")
        self.summary_label.configure(
            text=f"Total: {n} file{'s' if n != 1 else ''}" if n else "None yet",
            fg=SUCCESS if n else MUTED
        )

        # Clear list
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not self.files:
            self.empty_label = tk.Label(
                self.scroll_frame,
                text="No files selected yet.\nDrag some in or click '＋ Add Files'.",
                bg=BG, fg=MUTED, font=("Georgia", 10, "italic"), justify="center"
            )
            self.empty_label.pack(pady=40)
            return

        for i, path in enumerate(self.files):
            self._make_file_row(i, path)

    def _make_file_row(self, idx: int, path: str):
        row = tk.Frame(self.scroll_frame, bg=SURFACE, pady=0)
        row.pack(fill="x", pady=3)

        # Index number
        tk.Label(
            row, text=f"{idx+1:02d}", bg=SURFACE, fg=MUTED,
            font=("Courier New", 8), width=3, anchor="e"
        ).pack(side="left", padx=(10, 6), pady=10)

        # File icon based on extension
        ext = os.path.splitext(path)[1].lower()
        icon = {
            ".pdf": "📄", ".py": "🐍", ".txt": "📝", ".csv": "📊",
            ".xlsx": ".xls" and "📊", ".jpg": "🖼", ".jpeg": "🖼",
            ".png": "🖼", ".gif": "🖼", ".mp4": "🎬", ".mp3": "🎵",
            ".zip": "📦", ".json": "📋", ".md": "📝",
        }.get(ext, "📁")

        tk.Label(row, text=icon, bg=SURFACE, font=("Segoe UI Emoji", 14)).pack(side="left", padx=(0, 8))

        # File info
        info = tk.Frame(row, bg=SURFACE)
        info.pack(side="left", fill="x", expand=True, pady=8)

        name = os.path.basename(path)
        directory = os.path.dirname(path)

        tk.Label(
            info, text=name, bg=SURFACE, fg=TEXT,
            font=("Courier New", 9, "bold"), anchor="w"
        ).pack(fill="x")

        tk.Label(
            info, text=directory, bg=SURFACE, fg=MUTED,
            font=("Courier New", 7), anchor="w"
        ).pack(fill="x")

        # Try to get file size
        try:
            size = os.path.getsize(path)
            size_str = (
                f"{size} B" if size < 1024
                else f"{size/1024:.1f} KB" if size < 1024**2
                else f"{size/1024**2:.1f} MB"
            )
            tk.Label(
                info, text=size_str, bg=SURFACE, fg=ACCENT2,
                font=("Courier New", 7), anchor="w"
            ).pack(fill="x")
        except Exception:
            pass

        # Remove button
        remove_btn = tk.Label(
            row, text="✕", bg=SURFACE, fg=MUTED,
            font=("Courier New", 11), padx=12, cursor="hand2"
        )
        remove_btn.pack(side="right", pady=8)
        remove_btn.bind("<Button-1>", lambda e, p=path: self._remove_file(p))
        remove_btn.bind("<Enter>", lambda e: remove_btn.configure(fg=DANGER))
        remove_btn.bind("<Leave>", lambda e: remove_btn.configure(fg=MUTED))

        # Hover highlight on row
        for widget in [row, info]:
            widget.bind("<Enter>", lambda e, r=row: r.configure(bg=HOVER_BG))
            widget.bind("<Leave>", lambda e, r=row: r.configure(bg=SURFACE))


def main():
    if DND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
        print("⚠  tkinterdnd2 not found. Drag-and-drop disabled.")
        print("   Install it with: pip install tkinterdnd2")

    app = FileDropApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
