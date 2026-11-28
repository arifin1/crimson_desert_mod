"""Desktop window for adjusting every supported value without editing JSON.

A thin Tkinter layer over `session`: it shows the original, in-game and new
value of every inventory and item, lets the player change them, and applies
or reverts them. Settings are kept in `config.json` next to the program, the
same file the command line and double-click mode use.

Start it with `crimson-bag gui`, `crimson-bag-gui`, or CrimsonDesertMod.exe.
"""
from __future__ import annotations

import json
import queue
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk
from typing import Callable, Dict, List, Optional, Tuple

from . import __version__, session
from .backup import BackupStore, default_backup_dir
from .config import Config, parse_config
from .game import find_game_dir, is_game_dir, is_game_running
from .items import MAX_DURABILITY, ItemRequest
from .tables import LIMIT

TITLE = 'Crimson Desert Game Data Mod'
SHOW_OPTIONS = ('All items', 'Changed by these settings', 'Exact values only', 'Gear (has durability)',
                'Has a cooldown')
ARROW = ' → '


# ----------------------------------------------------------------- helpers

def _fmt_seconds(s: float) -> str:
    text = f'{s:g}'
    if s >= 120:
        text += f' ({s / 60:g} min)' if s < 7200 else f' ({s / 3600:g} h)'
    return text


def _fmt(old, new, fmt=str) -> str:
    return fmt(old) if new == old else fmt(old) + ARROW + fmt(new)


def parse_whole(text: str, low: int, high: int, what: str) -> Optional[int]:
    """'' -> None, else a whole number in [low, high]. Raises ValueError with a readable message."""
    text = text.strip().replace(',', '')
    if not text:
        return None
    try:
        value = int(text)
    except ValueError:
        raise ValueError(f'{what} must be a whole number') from None
    if not low <= value <= high:
        raise ValueError(f'{what} must be between {low:,} and {high:,}')
    return value


def parse_seconds(text: str, what: str) -> Optional[float]:
    """'' -> None, else a number of seconds, 0 or more."""
    text = text.strip().replace(',', '.')
    if not text:
        return None
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f'{what} must be a number of seconds') from None
    if value < 0:
        raise ValueError(f'{what} cannot be negative')
    return value


def _blank(value) -> str:
    if value is None:
        return ''
    return f'{value:g}' if isinstance(value, float) else str(value)


class ValuesDialog(simpledialog.Dialog):
    """A small modal form. fields: (key, label, initial text, hint, parser(text) -> value)."""

    def __init__(self, parent, title: str, intro: str, fields):
        self.intro, self.fields, self.entries, self.result = intro, fields, {}, None
        super().__init__(parent, title)

    def body(self, master):
        ttk.Label(master, text=self.intro, justify='left', wraplength=420).grid(
            row=0, column=0, columnspan=3, sticky='w', pady=(0, 10))
        first = None
        for i, (key, label, initial, hint, _) in enumerate(self.fields, start=1):
            ttk.Label(master, text=label).grid(row=i, column=0, sticky='w', padx=(0, 8), pady=3)
            e = ttk.Entry(master, width=14)
            e.insert(0, initial)
            e.grid(row=i, column=1, sticky='w', pady=3)
            ttk.Label(master, text=hint, foreground='#777').grid(row=i, column=2, sticky='w', padx=(8, 0))
            self.entries[key] = e
            first = first or e
        return first

    def validate(self):
        try:
            self.values = {key: parser(self.entries[key].get()) for key, _, _, _, parser in self.fields}
        except ValueError as e:
            messagebox.showerror(TITLE, str(e), parent=self)
            return False
        return True

    def apply(self):
        self.result = self.values


class Tasks:
    """Runs slow work on a thread and hands results back to the Tk thread.

    With `sync`, work runs immediately on the calling thread (for tests)."""

    def __init__(self, root: tk.Misc, sync: bool = False):
        self.root, self.sync, self.queue = root, sync, queue.Queue()
        if not sync:
            self.root.after(50, self._poll)

    def post(self, fn: Callable, *args) -> None:
        """Call `fn(*args)` on the Tk thread (safe from any thread)."""
        if self.sync:
            fn(*args)
        else:
            self.queue.put((fn, args))

    def run(self, work: Callable, done: Callable, failed: Callable) -> None:
        def job():
            try:
                result = work()
            except Exception as e:  # shown to the player, never swallowed
                self.post(failed, e)
            else:
                self.post(done, result)
        if self.sync:
            job()
        else:
            threading.Thread(target=job, daemon=True).start()

    def _poll(self):
        try:
            while True:
                fn, args = self.queue.get_nowait()
                fn(*args)
        except queue.Empty:
            pass
        self.root.after(50, self._poll)


# --------------------------------------------------------------------- app

class App:
    def __init__(self, root: tk.Tk, game: Optional[Path], backup_dir: Path, config_path: Path,
                 sync: bool = False):
        self.root, self.backup_dir, self.config_path = root, Path(backup_dir), Path(config_path)
        self.game: Optional[Path] = None
        self.store: Optional[BackupStore] = None
        self.values: Optional[session.GameValues] = None
        self.tasks = Tasks(root, sync)
        self.busy = False
        self.inventories: Dict[str, Tuple[Optional[int], Optional[int]]] = {}
        self.stacks: Dict[str, int] = {}
        self.durabilities: Dict[str, int] = {}
        self.cooldowns: Dict[str, float] = {}
        self._refresh_job = None

        root.title(f'{TITLE} {__version__}')
        root.minsize(900, 600)
        self._style()
        self._build()
        if game is not None:
            self.set_game(game)
        else:
            try:
                self.set_game(find_game_dir())
            except FileNotFoundError:
                self.status('Crimson Desert was not found through Steam. Choose the game folder.')

    # ------------------------------------------------------------ layout

    def _style(self):
        style = ttk.Style(self.root)
        if 'vista' in style.theme_names():
            style.theme_use('vista')
        line = tkfont.nametofont('TkDefaultFont').metrics('linespace')
        style.configure('Treeview', rowheight=int(line * 1.5))
        style.configure('Title.TLabel', font=('Segoe UI Semibold', 15))
        style.configure('Muted.TLabel', foreground='#666')
        style.configure('Accent.TButton', font=('Segoe UI Semibold', 10))

    def _build(self):
        root = self.root
        top = ttk.Frame(root, padding=(14, 12, 14, 4))
        top.pack(fill='x')
        ttk.Label(top, text=TITLE, style='Title.TLabel').pack(side='left')
        ttk.Button(top, text='Change…', command=self.choose_game).pack(side='right')
        self.game_label = ttk.Label(top, text='Game: not found', style='Muted.TLabel')
        self.game_label.pack(side='right', padx=8)

        # The footer is packed before the tabs so the tables, not the log, give up height.
        foot = ttk.Frame(root)
        foot.pack(side='bottom', fill='x')
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=14, pady=6)
        self._build_inventories()
        self._build_items()

        bottom = ttk.Frame(foot, padding=(14, 0, 14, 4))
        bottom.pack(fill='x')
        self.from_original = tk.BooleanVar(value=True)
        ttk.Checkbutton(bottom, variable=self.from_original,
                        text='Start from the original game values (anything not set here goes back to normal)'
                        ).pack(side='left')

        actions = ttk.Frame(foot, padding=(14, 4, 14, 6))
        actions.pack(fill='x')
        self.buttons: List[ttk.Button] = []
        for text, cmd, side, style in (('Load settings…', self.load_settings, 'left', 'TButton'),
                                       ('Save settings…', self.save_settings, 'left', 'TButton'),
                                       ('Apply to game', self.apply, 'right', 'Accent.TButton'),
                                       ('Revert game to original', self.revert, 'right', 'TButton')):
            b = ttk.Button(actions, text=text, command=cmd, style=style)
            b.pack(side=side, padx=(0, 8) if side == 'left' else (8, 0), ipadx=6, ipady=2)
            self.buttons.append(b)

        status = ttk.Frame(foot, padding=(14, 0, 14, 4))
        status.pack(fill='x')
        self.progress = ttk.Progressbar(status, length=180, mode='determinate')
        self.progress.pack(side='right')
        self.status_label = ttk.Label(status, text='', style='Muted.TLabel')
        self.status_label.pack(side='left', fill='x', expand=True)

        logf = ttk.Frame(foot, padding=(14, 0, 14, 12))
        logf.pack(fill='x')
        self.log_text = tk.Text(logf, height=5, wrap='word', state='disabled', relief='solid', borderwidth=1,
                                font=('Consolas', 9), background='#fafafa')
        scroll = ttk.Scrollbar(logf, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.log_text.pack(fill='x', expand=True)

    def _tree(self, parent, columns):
        frame = ttk.Frame(parent)
        tree = ttk.Treeview(frame, columns=[c for c, *_ in columns[1:]], selectmode='extended')
        for i, (cid, text, width, anchor) in enumerate(columns):
            col = '#0' if i == 0 else cid
            tree.heading(col, text=text, anchor=anchor)
            tree.column(col, width=width, anchor=anchor, stretch=True)
        scroll = ttk.Scrollbar(frame, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        tree.pack(fill='both', expand=True)
        tree.tag_configure('changed', foreground='#0a7d32')
        tree.tag_configure('exact', foreground='#1f5fbf')
        return frame, tree

    def _build_inventories(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text='  Inventories  ')
        ttk.Label(tab, style='Muted.TLabel', text='Slots in game = start + expansions you bought, up to max. '
                  'Double-click an inventory to change it. Character is your bag.').pack(anchor='w', pady=(0, 6))
        frame, self.inv_tree = self._tree(tab, [
            ('name', 'Inventory', 230, 'w'), ('orig', 'Original (start / max)', 170, 'center'),
            ('now', 'In game now', 140, 'center'), ('new', 'New (start / max)', 170, 'center')])
        self.inv_tree.bind('<Double-1>', lambda e: self.edit_inventory())
        row = ttk.Frame(tab)
        row.pack(side='bottom', fill='x', pady=(8, 0))
        frame.pack(fill='both', expand=True)
        ttk.Button(row, text='Change…', command=self.edit_inventory).pack(side='left')
        ttk.Button(row, text='Use original', command=self.reset_inventory).pack(side='left', padx=8)

    def _build_items(self):
        tab = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab, text='  Items  ')
        every = ttk.LabelFrame(tab, text=' Every item ', padding=(10, 6))
        every.pack(fill='x')
        self.stack_on, self.stack_var = tk.BooleanVar(), tk.StringVar(value='999')
        self.dur_on, self.dur_var = tk.BooleanVar(), tk.StringVar(value='1000')
        self.cool_on, self.cool_var = tk.BooleanVar(), tk.StringVar(value='1')
        rows = ((self.stack_on, self.stack_var, 'Stack size', 'Stackable items stack up to this. Single items stay single; bigger stacks are kept.'),
                (self.dur_on, self.dur_var, 'Durability', f'All gear gets at least this (normal: weapons 100, armor 25-40). Max {MAX_DURABILITY:,}.'),
                (self.cool_on, self.cool_var, 'Cooldown (seconds)', 'No item cooldown longer than this. 0 = no cooldown.'))
        for i, (on, var, label, hint) in enumerate(rows):
            ttk.Checkbutton(every, text=label, variable=on, width=20).grid(row=i, column=0, sticky='w', pady=2)
            ttk.Entry(every, textvariable=var, width=10).grid(row=i, column=1, sticky='w', padx=(0, 10))
            ttk.Label(every, text=hint, style='Muted.TLabel').grid(row=i, column=2, sticky='w')
            for v in (on, var):
                v.trace_add('write', lambda *_: self.schedule_refresh())

        filt = ttk.Frame(tab)
        filt.pack(fill='x', pady=(10, 6))
        ttk.Label(filt, text='Search').pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self.schedule_refresh())
        ttk.Entry(filt, textvariable=self.search_var, width=28).pack(side='left', padx=(6, 12))
        self.show_var = tk.StringVar(value=SHOW_OPTIONS[0])
        show = ttk.Combobox(filt, textvariable=self.show_var, values=SHOW_OPTIONS, state='readonly', width=26)
        show.pack(side='left')
        show.bind('<<ComboboxSelected>>', lambda e: self.refresh_items())
        self.count_label = ttk.Label(filt, style='Muted.TLabel')
        self.count_label.pack(side='right')

        frame, self.item_tree = self._tree(tab, [
            ('name', 'Item', 300, 'w'), ('stack', 'Stack size', 160, 'center'),
            ('dur', 'Durability', 150, 'center'), ('cool', 'Cooldown (s)', 200, 'center')])
        self.item_tree.bind('<Double-1>', lambda e: self.edit_items())
        row = ttk.Frame(tab)
        row.pack(side='bottom', fill='x', pady=(8, 0))
        frame.pack(fill='both', expand=True)
        ttk.Button(row, text='Set exact values…', command=self.edit_items).pack(side='left')
        ttk.Button(row, text='Clear exact values', command=self.clear_items).pack(side='left', padx=8)
        ttk.Label(row, style='Muted.TLabel', text='Green: changed by the settings above.  Blue: exact value set for that item.'
                  ).pack(side='right')

    # ------------------------------------------------------------ messages

    def status(self, text: str) -> None:
        self.status_label.configure(text=text)

    def log(self, text: str) -> None:
        self.log_text.configure(state='normal')
        self.log_text.insert('end', text + '\n')
        self.log_text.see('end')
        self.log_text.configure(state='disabled')

    def ask(self, question: str) -> bool:
        return messagebox.askyesno(TITLE, question, parent=self.root)

    def error(self, text: str) -> None:
        messagebox.showerror(TITLE, text, parent=self.root)

    def set_busy(self, busy: bool, text: str = '') -> None:
        self.busy = busy
        for b in self.buttons:
            b.state(['disabled'] if busy else ['!disabled'])
        self.progress.configure(value=0)
        if text:
            self.status(text)

    def on_progress(self, name: str, done: int, total: int) -> None:
        self.tasks.post(self._show_progress, name, done, total)

    def _show_progress(self, name, done, total):
        self.progress.configure(value=done * 100 / max(total, 1))
        self.status(f'Reading {name}: {done * 100 // max(total, 1)}%')

    # --------------------------------------------------------------- game

    def choose_game(self):
        folder = filedialog.askdirectory(parent=self.root, title='Choose the Crimson Desert folder')
        if folder:
            if not is_game_dir(Path(folder)):
                self.error(f'{folder} does not look like a Crimson Desert install.\n'
                           'Choose the folder that contains 0000, 0001, ... and CrimsonDesert.exe.')
                return
            self.set_game(Path(folder))

    def set_game(self, game: Path, keep_settings: bool = False) -> None:
        self.game = Path(game)
        self.store = BackupStore(self.backup_dir, self.game)
        self.game_label.configure(text=f'Game: {self.game}')
        self.set_busy(True, 'Reading the game data…')
        self.tasks.run(lambda: session.read_values(self.game, self.store),
                       lambda v: self._loaded(v, keep_settings), self._failed)

    def _loaded(self, values: session.GameValues, keep_settings: bool) -> None:
        self.values = values
        self.set_busy(False)
        if not keep_settings:
            if self.config_path.is_file():
                try:
                    self.set_config(self._read(self.config_path))
                    self.status(f'Loaded your settings from {self.config_path}')
                except (OSError, ValueError) as e:
                    self.set_config(session.infer_config(values))
                    self.error(f'Could not read {self.config_path}:\n{e}\n\nShowing the values in the game instead.')
            else:
                self.set_config(session.infer_config(values))
                untouched = not session.config_to_dict(self.collect(quiet=True) or Config({}))
                self.status('The game has its original values.' if untouched
                            else 'Filled in from the changes already in your game.')
        else:
            self.status('Done.')
        self.refresh_inventories()
        self.refresh_items()

    def _failed(self, e: Exception) -> None:
        self.set_busy(False, 'Something went wrong.')
        self.log(f'Error: {e}')
        self.error(str(e))

    # ----------------------------------------------------------- settings

    @staticmethod
    def _read(path: Path) -> Config:
        return parse_config(json.loads(Path(path).read_text(encoding='utf-8-sig')), path, allow_empty=True)

    def _canonical(self, names, wanted: str) -> str:
        """Match a name from a config file to the game's spelling (configs are case-insensitive)."""
        low = wanted.lower()
        return next((n for n in names if n.lower() == low), wanted)

    def set_config(self, config: Config) -> None:
        v = self.values
        inv_names = v.inventories if v else {}
        item_names = v.items if v else {}
        self.inventories = {self._canonical(inv_names, k): t for k, t in config.inventories.items()}
        it = config.items
        self.stacks = {self._canonical(item_names, k): n for k, n in it.stacks.items()}
        self.durabilities = {self._canonical(item_names, k): n for k, n in it.durabilities.items()}
        self.cooldowns = {self._canonical(item_names, k): n for k, n in it.cooldowns.items()}
        for on, var, value in ((self.stack_on, self.stack_var, it.stack_size),
                               (self.dur_on, self.dur_var, it.durability),
                               (self.cool_on, self.cool_var, it.cooldown_seconds)):
            on.set(value is not None)
            if value is not None:
                var.set(_blank(float(value)) if isinstance(value, float) else str(value))
        self.refresh_inventories()
        self.refresh_items()

    def item_request(self, quiet: bool = False) -> Optional[ItemRequest]:
        """The item settings, or None (after telling the player) if a box holds a bad value."""
        try:
            req = ItemRequest(stacks=dict(self.stacks), durabilities=dict(self.durabilities),
                              cooldowns=dict(self.cooldowns))
            if self.stack_on.get():
                req.stack_size = parse_whole(self.stack_var.get(), 2, 2 ** 63 - 1, 'Stack size')
            if self.dur_on.get():
                req.durability = parse_whole(self.dur_var.get(), 1, MAX_DURABILITY, 'Durability')
            if self.cool_on.get():
                req.cooldown_seconds = parse_seconds(self.cool_var.get(), 'Cooldown')
        except ValueError as e:
            if not quiet:
                self.error(str(e))
            return None
        return req

    def collect(self, quiet: bool = False) -> Optional[Config]:
        req = self.item_request(quiet)
        if req is None:
            return None
        return Config({k: t for k, t in self.inventories.items() if t != (None, None)}, req)

    def load_settings(self):
        path = filedialog.askopenfilename(parent=self.root, title='Load settings',
                                          filetypes=[('Settings', '*.json'), ('All files', '*.*')],
                                          initialdir=self.config_path.parent)
        if path:
            try:
                self.set_config(self._read(Path(path)))
            except (OSError, ValueError) as e:
                self.error(str(e))
                return
            self.status(f'Loaded {path}')

    def save_settings(self):
        config = self.collect()
        if config is None:
            return
        path = filedialog.asksaveasfilename(parent=self.root, title='Save settings', defaultextension='.json',
                                            filetypes=[('Settings', '*.json')],
                                            initialdir=self.config_path.parent, initialfile=self.config_path.name)
        if path:
            session.save_config(config, Path(path))
            self.status(f'Saved {path}')

    # -------------------------------------------------------- inventories

    def refresh_inventories(self) -> None:
        tree, v = self.inv_tree, self.values
        tree.delete(*tree.get_children())
        if not v:
            return
        for name in sorted(v.inventories, key=lambda n: (n != 'Character', n.lower())):
            o, now = v.original_inventories.get(name, v.inventories[name]), v.inventories[name]
            start, mx = self.inventories.get(name, (None, None))
            new = (o['start'] if start is None else start, o['max'] if mx is None else mx)
            tag = ('exact',) if (start, mx) != (None, None) and new != (o['start'], o['max']) else ()
            tree.insert('', 'end', iid=name, text=name, tags=tag, values=(
                f'{o["start"]} / {o["max"]}', f'{now["start"]} / {now["max"]}',
                f'{new[0]} / {new[1]}' if tag else 'original'))

    def edit_inventory(self) -> None:
        sel = self.inv_tree.selection()
        if not sel or not self.values:
            return
        name = sel[0]
        o = self.values.original_inventories.get(name, self.values.inventories[name])
        start, mx = self.inventories.get(name, (None, None))
        d = ValuesDialog(self.root, name, f'{name}: originally starts at {o["start"]} slots, max {o["max"]}.\n'
                         'Leave a box empty to keep the original value.', [
                             ('start', 'Start slots', _blank(start), f'original {o["start"]}',
                              lambda t: parse_whole(t, 1, LIMIT, 'Start')),
                             ('max', 'Max slots', _blank(mx), f'original {o["max"]}',
                              lambda t: parse_whole(t, 1, LIMIT, 'Max'))])
        if d.result is None:
            return
        s, m = d.result['start'], d.result['max']
        if (s if s is not None else o['start']) > (m if m is not None else o['max']):
            self.error('The start can\'t be larger than the max.')
            return
        self.inventories[name] = (s, m)
        self.refresh_inventories()
        self.inv_tree.selection_set(name)

    def reset_inventory(self) -> None:
        for name in self.inv_tree.selection():
            self.inventories.pop(name, None)
        self.refresh_inventories()

    # -------------------------------------------------------------- items

    def schedule_refresh(self) -> None:
        if self._refresh_job is not None:
            self.root.after_cancel(self._refresh_job)
        self._refresh_job = self.root.after(250, self.refresh_items)

    def refresh_items(self) -> None:
        self._refresh_job = None
        tree, v = self.item_tree, self.values
        tree.delete(*tree.get_children())
        if not v:
            return
        req = self.item_request(quiet=True) or ItemRequest(stacks=self.stacks, durabilities=self.durabilities,
                                                           cooldowns=self.cooldowns)
        search = self.search_var.get().strip().lower()
        show = self.show_var.get()
        exact_names = set(self.stacks) | set(self.durabilities) | set(self.cooldowns)
        shown = 0
        for name in sorted(v.items, key=str.lower):
            if search and search not in name.lower():
                continue
            o = v.original_items.get(name, v.items[name])
            new = session.preview(name, o, req)
            exact = name in exact_names
            changed = new != o
            if (show == SHOW_OPTIONS[1] and not changed or show == SHOW_OPTIONS[2] and not exact
                    or show == SHOW_OPTIONS[3] and 'durability' not in o
                    or show == SHOW_OPTIONS[4] and 'cooldown_seconds' not in o):
                continue
            tree.insert('', 'end', iid=name, text=name,
                        tags=('exact',) if exact else ('changed',) if changed else (), values=(
                            _fmt(o['stack'], new['stack'], lambda n: f'{n:,}'),
                            _fmt(o['durability'], new['durability']) if 'durability' in o else '',
                            _fmt(o['cooldown_seconds'], new['cooldown_seconds'], _fmt_seconds)
                            if 'cooldown_seconds' in o else ''))
            shown += 1
        self.count_label.configure(text=f'{shown:,} of {len(v.items):,} items')

    def edit_items(self) -> None:
        names = list(self.item_tree.selection())
        if not names or not self.values:
            return
        first = self.values.original_items.get(names[0], self.values.items[names[0]])
        many = len(names) > 1
        title = f'{len(names)} items' if many else names[0]
        fields = [('stack', 'Stack size', _blank(None if many else self.stacks.get(names[0])),
                   '' if many else f'original {first["stack"]:,}', lambda t: parse_whole(t, 1, 2 ** 63 - 1, 'Stack size'))]
        if many or 'durability' in first:
            fields.append(('durability', 'Durability', _blank(None if many else self.durabilities.get(names[0])),
                           '' if many else f'original {first["durability"]}',
                           lambda t: parse_whole(t, 1, MAX_DURABILITY, 'Durability')))
        if many or 'cooldown_seconds' in first:
            fields.append(('cooldown', 'Cooldown (seconds)', _blank(None if many else self.cooldowns.get(names[0])),
                           '' if many else f'original {_fmt_seconds(first["cooldown_seconds"])}',
                           lambda t: parse_seconds(t, 'Cooldown')))
        intro = ('An exact value wins over the "Every item" settings. Leave a box empty for no exact value.'
                 + ('\nDurability and cooldown only apply to selected items that have them.' if many else ''))
        d = ValuesDialog(self.root, title, intro, fields)
        if d.result is None:
            return
        items = self.values.original_items
        for name in names:
            o = items.get(name, self.values.items[name])
            for key, store, has in (('stack', self.stacks, True), ('durability', self.durabilities, 'durability' in o),
                                    ('cooldown', self.cooldowns, 'cooldown_seconds' in o)):
                if key not in d.result or not has:
                    continue
                if d.result[key] is None:
                    if not many:
                        store.pop(name, None)
                else:
                    store[name] = d.result[key]
        self.refresh_items()
        self.item_tree.selection_set([n for n in names if self.item_tree.exists(n)])

    def clear_items(self) -> None:
        for name in self.item_tree.selection():
            for store in (self.stacks, self.durabilities, self.cooldowns):
                store.pop(name, None)
        self.refresh_items()

    # ------------------------------------------------------ apply / revert

    def _ready(self) -> bool:
        if self.busy or not self.game or not self.values:
            return False
        if is_game_running():
            self.error('Close Crimson Desert first, then try again.')
            return False
        return True

    def apply(self) -> None:
        config = self.collect()
        if config is None or not self._ready():
            return
        fresh = self.from_original.get()
        if not self.ask('Apply these settings to the game?\n\n'
                        + ('The game starts from its original values, then these settings are applied.\n'
                           if fresh else 'These settings are applied on top of the values in the game now.\n')
                        + f'The original files are backed up first to:\n{self.backup_dir}'):
            return
        self.set_busy(True, 'Applying…')
        self.log('--- Apply ---')

        def work():
            lines = session.apply_config(self.game, self.store, config, from_original=fresh,
                                         progress=self.on_progress, log=lambda t: self.tasks.post(self.log, t))
            session.save_config(config, self.config_path)
            self.tasks.post(self.log, f'Settings saved to {self.config_path}')
            return lines
        self.tasks.run(work, lambda _: self.set_game(self.game, keep_settings=True), self._failed)

    def revert(self) -> None:
        if not self._ready():
            return
        if not self.store.entries():
            self.error('The game files were never changed by this tool, so there is nothing to revert.')
            return
        if not self.ask('Put the original game files back? Every change this tool made is undone.\n'
                        'Your settings stay in this window, so you can apply them again later.'):
            return
        self.set_busy(True, 'Reverting…')
        self.log('--- Revert ---')
        self.tasks.run(lambda: session.revert(self.game, self.store, log=lambda t: self.tasks.post(self.log, t)),
                       lambda _: self.set_game(self.game, keep_settings=True), self._failed)


def _program_dir() -> Path:
    from .easy import program_dir
    return program_dir()


def main(argv: Optional[List[str]] = None) -> int:
    """Open the window. Options: --game DIR, --backup-dir DIR, --config FILE."""
    import argparse
    p = argparse.ArgumentParser(prog='crimson-bag-gui', description=f'{TITLE}: the settings window.')
    p.add_argument('--game', type=Path)
    p.add_argument('--backup-dir', type=Path, default=None)
    p.add_argument('--config', type=Path, default=None, help='settings file (default: config.json next to the program)')
    args = p.parse_args(sys.argv[1:] if argv is None else argv)
    if sys.platform == 'win32':
        try:  # sharp text on high-DPI screens
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    root.geometry('1100x780')
    App(root, args.game, args.backup_dir or default_backup_dir(), args.config or _program_dir() / 'config.json')
    root.mainloop()
    return 0


if __name__ == '__main__':
    sys.exit(main())
