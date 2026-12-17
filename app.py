"""arbor - print a folder as an ASCII tree, like `tree`, with depth limit and ignore patterns."""
import fnmatch
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

DEFAULT_IGNORES = ".git, node_modules, __pycache__, .DS_Store"
MAX_LINES = 20000


def config_dir(name="arbor"):
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.expanduser("~/.config")
    path = os.path.join(base or os.path.expanduser("~"), name)
    os.makedirs(path, exist_ok=True)
    return path


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%d B" % n if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0


def split_patterns(text):
    return [p.strip() for p in text.replace("\n", ",").split(",") if p.strip()]


def is_ignored(name, patterns):
    return any(fnmatch.fnmatch(name, p) for p in patterns)


def entries(path, patterns):
    """Visible children of a folder: directories first, then files, each sorted by name."""
    try:
        with os.scandir(path) as it:
            items = [e for e in it if not is_ignored(e.name, patterns)]
    except OSError:
        return []
    def is_dir(e):
        try:
            return e.is_dir(follow_symlinks=False)
        except OSError:
            return False
    return sorted(items, key=lambda e: (not is_dir(e), e.name.lower()))


def folder_size(path, patterns):
    total = 0
    for e in entries(path, patterns):
        try:
            if e.is_symlink():
                continue
            total += folder_size(e.path, patterns) if e.is_dir(follow_symlinks=False) else e.stat().st_size
        except OSError:
            pass
    return total


def render(root_path, max_depth, patterns, sizes, ascii_only=True):
    """Return (list of lines, truncated flag)."""
    tee, last, bar, gap = ("|-- ", "`-- ", "|   ", "    ") if ascii_only else \
        ("├── ", "└── ", "│   ", "    ")
    lines = [os.path.basename(os.path.abspath(root_path)) or root_path]
    counts = {"dirs": 0, "files": 0}
    truncated = False

    def walk(path, prefix, depth):
        nonlocal truncated
        kids = entries(path, patterns)
        for i, e in enumerate(kids):
            if len(lines) >= MAX_LINES:
                truncated = True
                return
            try:
                folder = e.is_dir(follow_symlinks=False)
                size = folder_size(e.path, patterns) if folder and sizes else \
                    (0 if folder else e.stat().st_size)
            except OSError:
                folder, size = False, 0
            label = e.name + ("/" if folder else "") + (" [%s]" % human_size(size) if sizes else "")
            if e.is_symlink():
                label += " -> " + os.readlink(e.path)
            lines.append(prefix + (last if i == len(kids) - 1 else tee) + label)
            counts["dirs" if folder else "files"] += 1
            if folder and not e.is_symlink() and (max_depth <= 0 or depth < max_depth):
                walk(e.path, prefix + (gap if i == len(kids) - 1 else bar), depth + 1)

    walk(root_path, "", 1)
    lines.append("")
    lines.append("%d directories, %d files%s" % (counts["dirs"], counts["files"],
                                                 " (output truncated)" if truncated else ""))
    return lines, truncated


class Arbor:
    def __init__(self, root):
        self.root = root
        root.title("arbor")
        root.geometry("760x600")
        self.config_path = os.path.join(config_dir(), "settings.json")
        saved = self.load_settings()
        self.folder = tk.StringVar(value=saved.get("folder", ""))
        self.depth = tk.IntVar(value=saved.get("depth", 3))
        self.sizes = tk.BooleanVar(value=saved.get("sizes", False))
        self.unicode = tk.BooleanVar(value=False)
        self.ignores = tk.StringVar(value=saved.get("ignores", DEFAULT_IGNORES))
        top = ttk.Frame(root, padding=6)
        top.pack(fill="x")
        ttk.Button(top, text="Pick folder...", command=self.pick).pack(side="left")
        ttk.Entry(top, textvariable=self.folder).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(top, text="Print tree", command=self.run).pack(side="left")
        opts = ttk.Frame(root, padding=(6, 0))
        opts.pack(fill="x")
        ttk.Label(opts, text="Depth (0 = all)").pack(side="left")
        ttk.Spinbox(opts, from_=0, to=50, textvariable=self.depth, width=4).pack(side="left", padx=4)
        ttk.Label(opts, text="Ignore").pack(side="left")
        ttk.Entry(opts, textvariable=self.ignores, width=36).pack(side="left", padx=4)
        ttk.Checkbutton(opts, text="Sizes", variable=self.sizes).pack(side="left")
        ttk.Checkbutton(opts, text="Box lines", variable=self.unicode).pack(side="left")
        bar = ttk.Frame(root, padding=6)
        bar.pack(fill="x")
        ttk.Button(bar, text="Copy", command=self.copy).pack(side="left")
        ttk.Button(bar, text="Save as text...", command=lambda: self.save(False)).pack(side="left", padx=4)
        ttk.Button(bar, text="Save as Markdown...", command=lambda: self.save(True)).pack(side="left")
        self.out = tk.Text(root, font=("TkFixedFont", 11), wrap="none")
        self.out.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        root.bind("<Control-o>", lambda e: self.pick())
        root.bind("<Control-Return>", lambda e: self.run())

    def load_settings(self):
        try:
            with open(self.config_path) as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return {}

    def pick(self):
        path = filedialog.askdirectory(title="Folder to print")
        if path:
            self.folder.set(path)
            self.run()

    def run(self):
        path = self.folder.get().strip()
        if not os.path.isdir(path):
            self.out.delete("1.0", "end")
            self.out.insert("1.0", "Pick a folder first (Ctrl+O).")
            return
        try:
            depth = int(self.depth.get())
        except (tk.TclError, ValueError):
            depth = 3
        lines, _ = render(path, depth, split_patterns(self.ignores.get()), self.sizes.get(),
                          not self.unicode.get())
        self.out.delete("1.0", "end")
        self.out.insert("1.0", "\n".join(lines))
        with open(self.config_path, "w") as fh:
            json.dump({"folder": path, "depth": depth, "sizes": self.sizes.get(),
                       "ignores": self.ignores.get()}, fh)

    def text(self):
        return self.out.get("1.0", "end").rstrip("\n")

    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.text())

    def save(self, markdown):
        ext = ".md" if markdown else ".txt"
        name = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[("Text", "*" + ext)])
        if not name:
            return
        body = "```\n%s\n```\n" % self.text() if markdown else self.text() + "\n"
        try:
            with open(name, "w", encoding="utf-8") as fh:
                fh.write(body)
        except OSError as err:
            messagebox.showerror("arbor", str(err))


def main():
    root = tk.Tk()
    Arbor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
