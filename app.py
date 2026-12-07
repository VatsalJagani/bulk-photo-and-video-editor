"""Bulk Photo Editor: fix, resize, sort and re-date a folder of photos."""

import importlib.util
import os
import re
import threading
import tkinter as tk
from tkinter import filedialog, ttk

import logger_manager
from image_processing.base_processor import list_images
from image_processing.horizontal_vertical_separate import (
    SeparateHorizontalVerticalImagesProcessor,
)
from image_processing.image_capture_date_change import (
    ImageCapturedDateChangeProcessor,
    parse_date,
)
from image_processing.reduce_image_size import ReduceImageSizeProcessor
from image_processing.resize_image_to_aspect_ratio import (
    RESIZE_STRATEGY_BLANK_SIDES,
    RESIZE_STRATEGY_CROP,
    RESIZE_STRATEGY_STRETCH,
    ResizeImageToAspectRatioProcessor,
)

try:  # Drag and drop is a nice extra; "Choose folder" always works.
    from tkinterdnd2 import DND_FILES, TkinterDnD
except ImportError:  # pragma: no cover - depends on the machine
    TkinterDnD = None
    DND_FILES = None

logger = logger_manager.setup_logging("app")

ACCENT = "#4f46e5"
ACCENT_DARK = "#4338ca"
BG = "#f6f7fb"
CARD = "#ffffff"
TEXT = "#18181b"
MUTED = "#6b7280"
BORDER = "#e4e4e7"
STATUS_COLORS = {"info": MUTED, "success": "#15803d", "error": "#b91c1c"}
POLL_MS = 150
AI_MODULES = ("torch", "albumentations", "check_orientation")


def parse_size(value):
    """Read sizes like ``1920x1080``, ``1920*1080``, ``16:9`` or ``16 x 9``."""
    match = re.fullmatch(r"\s*(\d+)\s*[x×X*:]\s*(\d+)\s*", value or "")
    if not match or 0 in (int(match.group(1)), int(match.group(2))):
        raise ValueError("Enter a size like 1920x1080 or a ratio like 16:9.")
    return int(match.group(1)), int(match.group(2))


def parse_factor(value):
    try:
        factor = float(value)
    except (TypeError, ValueError):
        factor = 0
    if not 0 < factor < 1:
        raise ValueError("Enter a scale between 0.1 and 0.9, for example 0.5.")
    return factor


def summary(action, counts, labels=("changed", "already fine")):
    """Turn a processor's counts into one short status line."""
    first, second, failed = counts
    text = f"{action}: {first} {labels[0]}, {second} {labels[1]}."
    if failed:
        text += f" {failed} could not be read, see the log file."
    return text


class BulkPhotoEditor:
    def __init__(self, root):
        self.root = root
        self.folder = tk.StringVar()
        self.folder_info = tk.StringVar(value="No folder yet")
        self.status = tk.StringVar(value="Choose a folder to start.")
        self.progress = tk.DoubleVar()
        self.progress_text = tk.StringVar()
        self.size = tk.StringVar(value="15360x8640")
        self.strategy = tk.StringVar(value=RESIZE_STRATEGY_CROP)
        self.exact_size = tk.BooleanVar(value=False)
        self.date = tk.StringVar(value="2023-10-01")
        self.factor = tk.StringVar(value="0.5")
        self.action_buttons = []
        self.job = None

        root.title("Bulk Photo Editor")
        root.configure(bg=BG)
        root.minsize(560, 640)
        self._style()
        self._build()

    # ── Layout ──────────────────────────────────────────────────────────

    def _style(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        base = ("Segoe UI", 10) if os.name == "nt" else ("Helvetica", 11)
        style.configure(".", background=BG, foreground=TEXT, font=base)
        style.configure("Card.TFrame", background=CARD)
        style.configure("Card.TLabel", background=CARD)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
        style.configure("Title.TLabel", font=(base[0], base[1] + 7, "bold"))
        style.configure(
            "Section.TLabel", background=CARD, font=(base[0], base[1], "bold")
        )
        style.configure("Card.TRadiobutton", background=CARD)
        style.configure("Card.TCheckbutton", background=CARD)
        style.configure(
            "Accent.TButton",
            background=ACCENT,
            foreground="white",
            borderwidth=0,
            padding=(14, 6),
        )
        style.map(
            "Accent.TButton",
            background=[("disabled", "#c7c9f5"), ("active", ACCENT_DARK)],
            foreground=[("disabled", "white")],
        )
        style.configure("TButton", padding=(12, 6))
        style.configure(
            "Horizontal.TProgressbar",
            background=ACCENT,
            troughcolor=BORDER,
            borderwidth=0,
        )

    def _build(self):
        outer = ttk.Frame(self.root, padding=20)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(outer, text="Bulk Photo Editor", style="Title.TLabel").pack(
            anchor=tk.W
        )
        ttk.Label(
            outer,
            text="Edits replace the original photos, so keep a copy first.",
            style="Muted.TLabel",
        ).pack(anchor=tk.W, pady=(2, 14))

        self._folder_card(outer)

        self._card(
            outer,
            "Fix rotation with AI",
            "Turns sideways and upside-down photos upright.",
            "Fix rotation",
            self.fix_rotation,
        )

        resize = self._card(
            outer,
            "Resize",
            "Portrait photos get the portrait version of the size.",
            "Resize",
            self.resize,
        )
        row = ttk.Frame(resize, style="Card.TFrame")
        row.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(row, text="Size", style="Card.TLabel").pack(side=tk.LEFT)
        ttk.Entry(row, textvariable=self.size, width=14).pack(
            side=tk.LEFT, padx=(6, 14)
        )
        for text, value in (
            ("Crop", RESIZE_STRATEGY_CROP),
            ("Stretch", RESIZE_STRATEGY_STRETCH),
            ("Add borders", RESIZE_STRATEGY_BLANK_SIDES),
        ):
            ttk.Radiobutton(
                row,
                text=text,
                value=value,
                variable=self.strategy,
                style="Card.TRadiobutton",
            ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(
            resize,
            text="Also scale to exactly this size",
            variable=self.exact_size,
            style="Card.TCheckbutton",
        ).pack(anchor=tk.W, pady=(6, 0))

        self._card(
            outer,
            "Sort landscape and portrait",
            "Adds h_ or v_ to the start of each file name.",
            "Sort",
            self.sort_orientation,
        )

        date_card = self._card(
            outer,
            "Change capture date",
            "Keeps each photo's time of day. JPEG only.",
            "Change date",
            self.change_date,
        )
        row = ttk.Frame(date_card, style="Card.TFrame")
        row.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(row, text="Date (YYYY-MM-DD)", style="Card.TLabel").pack(
            side=tk.LEFT
        )
        ttk.Entry(row, textvariable=self.date, width=14).pack(side=tk.LEFT, padx=6)

        reduce_card = self._card(
            outer,
            "Reduce size",
            "Shrinks width and height by the same scale.",
            "Reduce",
            self.reduce_size,
        )
        row = ttk.Frame(reduce_card, style="Card.TFrame")
        row.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(row, text="Scale (0.1 to 0.9)", style="Card.TLabel").pack(
            side=tk.LEFT
        )
        ttk.Entry(row, textvariable=self.factor, width=8).pack(side=tk.LEFT, padx=6)

        status = ttk.Frame(outer)
        status.pack(fill=tk.X, pady=(10, 0))
        ttk.Progressbar(status, variable=self.progress, maximum=100).pack(fill=tk.X)
        line = ttk.Frame(status)
        line.pack(fill=tk.X, pady=(6, 0))
        self.status_label = ttk.Label(
            line, textvariable=self.status, style="Muted.TLabel", wraplength=440
        )
        self.status_label.pack(side=tk.LEFT, anchor=tk.W)
        ttk.Label(line, textvariable=self.progress_text, style="Muted.TLabel").pack(
            side=tk.RIGHT
        )

    def _folder_card(self, parent):
        card = tk.Frame(
            parent,
            bg=CARD,
            highlightthickness=2,
            highlightbackground="#c7c9f5",
            padx=16,
            pady=14,
        )
        card.pack(fill=tk.X, pady=(0, 10))
        text = ttk.Frame(card, style="Card.TFrame")
        text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        hint = "Drop a photo folder here" if TkinterDnD else "Choose a photo folder"
        ttk.Label(text, text=hint, style="Section.TLabel").pack(anchor=tk.W)
        ttk.Label(text, textvariable=self.folder_info, style="CardMuted.TLabel").pack(
            anchor=tk.W
        )
        ttk.Button(card, text="Choose folder…", command=self.choose_folder).pack(
            side=tk.RIGHT
        )
        if TkinterDnD and hasattr(card, "drop_target_register"):
            card.drop_target_register(DND_FILES)
            card.dnd_bind("<<Drop>>", self.on_drop)

    def _card(self, parent, title, subtitle, button_text, command):
        card = ttk.Frame(parent, style="Card.TFrame", padding=(16, 12))
        card.pack(fill=tk.X, pady=(0, 10))
        head = ttk.Frame(card, style="Card.TFrame")
        head.pack(fill=tk.X)
        text = ttk.Frame(head, style="Card.TFrame")
        text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(text, text=title, style="Section.TLabel").pack(anchor=tk.W)
        ttk.Label(text, text=subtitle, style="CardMuted.TLabel").pack(anchor=tk.W)
        button = ttk.Button(head, text=button_text, style="Accent.TButton")
        button.configure(command=command)
        button.pack(side=tk.RIGHT)
        self.action_buttons.append(button)
        return card

    # ── Folder ──────────────────────────────────────────────────────────

    def on_drop(self, event):
        paths = self.root.tk.splitlist(event.data)
        if paths:
            path = paths[0]
            self.set_folder(path if os.path.isdir(path) else os.path.dirname(path))

    def choose_folder(self):
        path = filedialog.askdirectory(title="Choose a photo folder")
        if path:
            self.set_folder(path)

    def set_folder(self, path):
        if not os.path.isdir(path):
            self.show("That is not a folder.", "error")
            return
        self.folder.set(path)
        count = self.refresh_count()
        self.show("Ready." if count else "No JPEG or PNG photos in this folder.")

    def refresh_count(self):
        path = self.folder.get()
        count = len(list_images(path))
        self.folder_info.set(f"{path}  ·  {count} photo{'s' if count != 1 else ''}")
        return count

    # ── Actions ─────────────────────────────────────────────────────────

    def fix_rotation(self):
        missing = [m for m in AI_MODULES if importlib.util.find_spec(m) is None]
        if missing:
            logger.error("AI rotation needs: %s", ", ".join(missing))
            self.show(
                "AI rotation needs extra packages: pip install -r "
                "requirements-ai.txt",
                "error",
            )
            return
        from image_processing.fix_image_orientation_with_ml import (
            AiBasedImageRotationProcessor,
        )

        self.start(
            "Fixing rotation (the first run loads the AI model)",
            AiBasedImageRotationProcessor,
            (),
            lambda r: summary("Rotation", r, ("turned upright", "already upright")),
        )

    def resize(self):
        try:
            size = parse_size(self.size.get())
        except ValueError as exc:
            self.show(str(exc), "error")
            return
        self.start(
            "Resizing",
            ResizeImageToAspectRatioProcessor,
            (size, self.strategy.get(), self.exact_size.get()),
            lambda r: summary("Resize", r, ("resized", "already the right size")),
        )

    def sort_orientation(self):
        self.start(
            "Sorting",
            SeparateHorizontalVerticalImagesProcessor,
            (),
            lambda r: summary("Sorted", r, ("landscape", "portrait")),
        )

    def change_date(self):
        try:
            date = parse_date(self.date.get())
        except ValueError as exc:
            self.show(str(exc), "error")
            return
        self.start(
            "Changing capture date",
            ImageCapturedDateChangeProcessor,
            (date,),
            lambda r: summary("Capture date", r, ("changed", "skipped")),
        )

    def reduce_size(self):
        try:
            factor = parse_factor(self.factor.get())
        except ValueError as exc:
            self.show(str(exc), "error")
            return
        self.start(
            "Reducing size",
            ReduceImageSizeProcessor,
            (factor,),
            lambda r: summary("Reduce", r, ("made smaller", "already small")),
        )

    # ── Running a job ───────────────────────────────────────────────────

    def start(self, label, processor_cls, args, describe):
        folder = self.folder.get()
        if not folder or not os.path.isdir(folder):
            self.show("Choose a photo folder first.", "error")
            return
        images = list_images(folder)
        if not images:
            self.show("No JPEG or PNG photos in this folder.", "error")
            return

        self.job = processor_cls(logger, images)
        self.describe = describe
        self.set_busy(True)
        self.progress.set(0)
        self.progress_text.set(f"0 / {len(images)}")
        self.show(f"{label}…")
        logger.info("%s: %s photos in %s", label, len(images), folder)
        self.thread = threading.Thread(target=self.job.run, args=args, daemon=True)
        self.thread.start()
        self.root.after(POLL_MS, self.poll)

    def poll(self):
        job = self.job
        if job.total:
            self.progress.set(job.done / job.total * 100)
        self.progress_text.set(f"{job.done} / {job.total}")
        if self.thread.is_alive():
            self.root.after(POLL_MS, self.poll)
            return

        self.set_busy(False)
        if job.error:
            self.show(f"Stopped: {job.error}", "error")
        else:
            failed = job.result[2]
            self.show(self.describe(job.result), "error" if failed else "success")
        self.refresh_count()

    def set_busy(self, busy):
        for button in self.action_buttons:
            button.state(["disabled"] if busy else ["!disabled"])

    def show(self, message, kind="info"):
        self.status.set(message)
        self.status_label.configure(foreground=STATUS_COLORS[kind])


def main():
    logger.info("App started.")
    root = TkinterDnD.Tk() if TkinterDnD else tk.Tk()
    BulkPhotoEditor(root)
    root.mainloop()
    logger.info("App exited.")


if __name__ == "__main__":
    main()
