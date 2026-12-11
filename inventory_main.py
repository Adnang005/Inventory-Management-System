"""
StockPro — Inventory Management System
Week 6 Final Python Project

A complete, attractive inventory management application using:
  - Object-Oriented Design (models/manager classes)
  - Tkinter GUI with a dark industrial theme
  - JSON data persistence
  - Full CRUD operations, search, filtering, validation
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import os, sys

# Ensure local imports work when running from project root
sys.path.insert(0, os.path.dirname(__file__))

from inventory_seed_data import seed_if_empty, SAMPLE_DATA
from inventory_manager import InventoryManager

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "inventory.json")

# ── Colour Palette ─────────────────────────────────────────────────────────────
C = {
    "bg":           "#0F172A",   # deep navy
    "panel":        "#1E293B",   # slate panel
    "panel2":       "#162032",   # slightly deeper panel
    "card":         "#1E3A5F",   # blue card
    "accent":       "#06B6D4",   # electric teal
    "accent2":      "#0EA5E9",   # sky blue
    "success":      "#10B981",   # emerald green
    "warning":      "#F59E0B",   # amber
    "danger":       "#EF4444",   # red
    "text":         "#F1F5F9",   # near-white
    "muted":        "#94A3B8",   # slate muted
    "border":       "#334155",   # border
    "input_bg":     "#0F172A",   # input background
    "row_even":     "#1E293B",
    "row_odd":      "#162032",
    "row_sel":      "#1E3A5F",
    "header_bg":    "#0F172A",
}

CATEGORIES = ["Electronics", "Furniture", "Stationery", "Health & Safety", "Tools", "Other"]

# ─────────────────────────────────────────────────────────────────────────────
class StockProApp(tk.Tk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        seed_if_empty(DATA_FILE)
        self.manager = InventoryManager()

        self.title("StockPro — Inventory Management")
        self.geometry("1280x780")
        self.minsize(1100, 680)
        self.configure(bg=C["bg"])

        self._setup_fonts()
        self._setup_style()
        self._build_ui()
        self._load_table()
        self._update_stats()

    # ── Fonts & Style ──────────────────────────────────────────────────────────

    def _setup_fonts(self):
        self.f_title   = tkfont.Font(family="Helvetica", size=22, weight="bold")
        self.f_heading = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.f_body    = tkfont.Font(family="Helvetica", size=10)
        self.f_mono    = tkfont.Font(family="Courier",   size=10)
        self.f_small   = tkfont.Font(family="Helvetica", size=9)
        self.f_stat    = tkfont.Font(family="Helvetica", size=18, weight="bold")
        self.f_stat_lbl= tkfont.Font(family="Helvetica", size=9)
        self.f_badge   = tkfont.Font(family="Helvetica", size=8, weight="bold")

    def _setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Treeview (table)
        style.configure("Inv.Treeview",
            background=C["row_even"], foreground=C["text"],
            fieldbackground=C["row_even"], rowheight=32,
            font=("Courier", 10), borderwidth=0)
        style.configure("Inv.Treeview.Heading",
            background=C["header_bg"], foreground=C["accent"],
            font=("Helvetica", 10, "bold"), borderwidth=0, relief="flat",
            padding=(8, 6))
        style.map("Inv.Treeview",
            background=[("selected", C["row_sel"])],
            foreground=[("selected", C["text"])])
        style.layout("Inv.Treeview", [("Inv.Treeview.treearea", {"sticky": "nswe"})])

        # Scrollbar
        style.configure("Dark.Vertical.TScrollbar",
            background=C["panel"], troughcolor=C["bg"],
            arrowcolor=C["muted"], bordercolor=C["bg"])

        # Entry
        style.configure("Dark.TEntry",
            fieldbackground=C["input_bg"], foreground=C["text"],
            insertcolor=C["accent"], bordercolor=C["border"],
            lightcolor=C["border"], darkcolor=C["border"])

        # Combobox
        style.configure("Dark.TCombobox",
            fieldbackground=C["input_bg"], foreground=C["text"],
            background=C["panel"], selectbackground=C["card"],
            arrowcolor=C["accent"])
        style.map("Dark.TCombobox",
            fieldbackground=[("readonly", C["input_bg"])],
            foreground=[("readonly", C["text"])])

    # ── UI Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Top Bar
        topbar = tk.Frame(self, bg=C["panel"], height=64)
        topbar.pack(fill="x", side="top")
        topbar.pack_propagate(False)

        tk.Label(topbar, text="◈", font=self.f_title,
                 fg=C["accent"], bg=C["panel"]).pack(side="left", padx=(18, 6), pady=8)
        tk.Label(topbar, text="StockPro", font=self.f_title,
                 fg=C["text"], bg=C["panel"]).pack(side="left", pady=8)
        tk.Label(topbar, text="Inventory Management System", font=self.f_body,
                 fg=C["muted"], bg=C["panel"]).pack(side="left", padx=(8, 0), pady=8)

        # separator line under topbar
        tk.Frame(self, bg=C["accent"], height=2).pack(fill="x")

        # ── Main Body: left sidebar + right content
        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True)

        self._build_sidebar(body)
        self._build_content(body)

    def _build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=C["panel2"], width=260)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Stats title
        tk.Label(sidebar, text="DASHBOARD", font=self.f_badge,
                 fg=C["accent"], bg=C["panel2"], pady=0).pack(anchor="w", padx=18, pady=(20, 4))
        tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", padx=18)

        # Stat cards container
        self.stat_frame = tk.Frame(sidebar, bg=C["panel2"])
        self.stat_frame.pack(fill="x", padx=12, pady=10)

        self._stat_vars = {}
        stats_def = [
            ("total_items",   "Total Items",       C["accent"]),
            ("total_units",   "Total Units",       C["accent2"]),
            ("total_value",   "Stock Value ($)",   C["success"]),
            ("low_stock",     "Low Stock",         C["warning"]),
            ("out_of_stock",  "Out of Stock",      C["danger"]),
            ("categories",    "Categories",        C["muted"]),
        ]
        for key, label, color in stats_def:
            card = tk.Frame(self.stat_frame, bg=C["panel"], bd=0,
                            highlightthickness=1, highlightbackground=C["border"])
            card.pack(fill="x", pady=4)
            var = tk.StringVar(value="—")
            self._stat_vars[key] = var
            tk.Label(card, textvariable=var, font=self.f_stat,
                     fg=color, bg=C["panel"], anchor="w").pack(anchor="w", padx=14, pady=(8, 0))
            tk.Label(card, text=label, font=self.f_stat_lbl,
                     fg=C["muted"], bg=C["panel"], anchor="w").pack(anchor="w", padx=14, pady=(0, 8))

        # Low stock alert list
        tk.Frame(sidebar, bg=C["border"], height=1).pack(fill="x", padx=18, pady=(6, 0))
        tk.Label(sidebar, text="⚠ ALERTS", font=self.f_badge,
                 fg=C["warning"], bg=C["panel2"]).pack(anchor="w", padx=18, pady=(10, 4))

        alert_outer = tk.Frame(sidebar, bg=C["panel2"])
        alert_outer.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.alert_box = tk.Text(alert_outer, bg=C["panel"], fg=C["text"],
                                 font=self.f_small, bd=0, relief="flat",
                                 state="disabled", wrap="word",
                                 highlightthickness=1, highlightbackground=C["border"],
                                 cursor="arrow", padx=8, pady=6)
        self.alert_box.pack(fill="both", expand=True)
        self.alert_box.tag_config("critical", foreground=C["danger"])
        self.alert_box.tag_config("low",      foreground=C["warning"])
        self.alert_box.tag_config("label",    foreground=C["muted"])

    def _build_content(self, parent):
        content = tk.Frame(parent, bg=C["bg"])
        content.pack(side="left", fill="both", expand=True)

        # ── Toolbar row
        toolbar = tk.Frame(content, bg=C["panel"], height=54)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        # Search
        tk.Label(toolbar, text="🔍", fg=C["muted"], bg=C["panel"],
                 font=self.f_body).pack(side="left", padx=(14, 2), pady=14)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._on_search())
        search_entry = tk.Entry(toolbar, textvariable=self.search_var,
                                font=self.f_body, bg=C["input_bg"], fg=C["text"],
                                insertbackground=C["accent"], bd=0, relief="flat",
                                highlightthickness=1, highlightbackground=C["border"],
                                width=24)
        search_entry.pack(side="left", pady=14, ipady=4, padx=(0, 16))
        search_entry.insert(0, "Search products…")
        search_entry.config(fg=C["muted"])
        search_entry.bind("<FocusIn>",  lambda e: self._clear_placeholder(search_entry))
        search_entry.bind("<FocusOut>", lambda e: self._set_placeholder(search_entry))

        # Category filter
        tk.Label(toolbar, text="Category:", fg=C["muted"], bg=C["panel"],
                 font=self.f_small).pack(side="left", padx=(0, 4))
        self.cat_filter = tk.StringVar(value="All")
        cat_cb = ttk.Combobox(toolbar, textvariable=self.cat_filter,
                              values=["All"] + CATEGORIES,
                              state="readonly", style="Dark.TCombobox", width=14,
                              font=self.f_body)
        cat_cb.pack(side="left", pady=14, padx=(0, 12))
        cat_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter())

        # Status filter
        tk.Label(toolbar, text="Status:", fg=C["muted"], bg=C["panel"],
                 font=self.f_small).pack(side="left", padx=(0, 4))
        self.status_filter = tk.StringVar(value="All")
        status_cb = ttk.Combobox(toolbar, textvariable=self.status_filter,
                                 values=["All", "good", "moderate", "low", "out_of_stock"],
                                 state="readonly", style="Dark.TCombobox", width=14,
                                 font=self.f_body)
        status_cb.pack(side="left", pady=14, padx=(0, 16))
        status_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter())

        # Sort
        tk.Label(toolbar, text="Sort by:", fg=C["muted"], bg=C["panel"],
                 font=self.f_small).pack(side="left", padx=(0, 4))
        self.sort_var = tk.StringVar(value="Name")
        sort_cb = ttk.Combobox(toolbar, textvariable=self.sort_var,
                               values=["Name", "Category", "Qty ↑", "Qty ↓", "Price ↑", "Price ↓", "Value ↓"],
                               state="readonly", style="Dark.TCombobox", width=10,
                               font=self.f_body)
        sort_cb.pack(side="left", pady=14, padx=(0, 16))
        sort_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter())

        # Action buttons (right side)
        for (text, color, cmd) in [
            ("+ Add Item",  C["success"], self._open_add_dialog),
            ("✎ Edit",      C["accent2"], self._open_edit_dialog),
            ("✕ Delete",    C["danger"],  self._delete_selected),
            ("↻ Refresh",   C["muted"],   self._refresh),
        ]:
            self._btn(toolbar, text, color, cmd).pack(side="right", padx=4, pady=10)

        # ── Table area
        table_frame = tk.Frame(content, bg=C["bg"])
        table_frame.pack(fill="both", expand=True, padx=12, pady=(8, 0))

        cols = ("ID", "Name", "Category", "Qty", "Price", "Total Value", "Supplier", "Min Stock", "Status", "Updated")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                 style="Inv.Treeview", selectmode="browse")

        col_conf = {
            "ID":          (90,  "w"),
            "Name":        (190, "w"),
            "Category":    (115, "center"),
            "Qty":         (60,  "center"),
            "Price":       (80,  "e"),
            "Total Value": (100, "e"),
            "Supplier":    (140, "w"),
            "Min Stock":   (80,  "center"),
            "Status":      (105, "center"),
            "Updated":     (135, "center"),
        }
        for col, (w, anchor) in col_conf.items():
            self.tree.heading(col, text=col, anchor=anchor)
            self.tree.column(col, width=w, minwidth=40, anchor=anchor)

        # scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical",
                            command=self.tree.yview, style="Dark.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", lambda e: self._open_edit_dialog())
        self.tree.tag_configure("out",      background="#1F0F0F", foreground=C["danger"])
        self.tree.tag_configure("low",      background="#1A1200", foreground=C["warning"])
        self.tree.tag_configure("moderate", background="#1A1500", foreground="#D97706")
        self.tree.tag_configure("good",     background=C["row_even"], foreground=C["text"])
        self.tree.tag_configure("odd_good", background=C["row_odd"],  foreground=C["text"])

        # ── Status bar
        statusbar = tk.Frame(content, bg=C["panel"], height=28)
        statusbar.pack(fill="x", side="bottom")
        statusbar.pack_propagate(False)
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(statusbar, textvariable=self.status_var, fg=C["muted"],
                 bg=C["panel"], font=self.f_small, anchor="w").pack(side="left", padx=12, pady=4)
        self.count_var = tk.StringVar(value="0 items")
        tk.Label(statusbar, textvariable=self.count_var, fg=C["accent"],
                 bg=C["panel"], font=self.f_small).pack(side="right", padx=12, pady=4)

    # ── Widgets Helpers ────────────────────────────────────────────────────────

    def _btn(self, parent, text, color, cmd):
        btn = tk.Button(parent, text=text, command=cmd,
                        bg=color, fg=C["bg"], font=self.f_badge,
                        relief="flat", bd=0, padx=12, pady=0,
                        activebackground=C["accent"], activeforeground=C["bg"],
                        cursor="hand2")
        return btn

    def _clear_placeholder(self, entry):
        if entry.get() == "Search products…":
            entry.delete(0, "end")
            entry.config(fg=C["text"])

    def _set_placeholder(self, entry):
        if not entry.get():
            entry.insert(0, "Search products…")
            entry.config(fg=C["muted"])

    # ── Table Population ───────────────────────────────────────────────────────

    def _get_sorted_filtered_items(self):
        query = self.search_var.get()
        if query and query != "Search products…":
            items = self.manager.search(query)
        else:
            items = self.manager.get_all_items()

        # Category filter
        cat = self.cat_filter.get()
        if cat != "All":
            items = [i for i in items if i.category == cat]

        # Status filter
        st = self.status_filter.get()
        if st != "All":
            items = [i for i in items if i.stock_status() == st]

        # Sort
        sort_key = self.sort_var.get()
        if sort_key == "Name":
            items.sort(key=lambda x: x.name.lower())
        elif sort_key == "Category":
            items.sort(key=lambda x: x.category)
        elif sort_key == "Qty ↑":
            items.sort(key=lambda x: x.quantity)
        elif sort_key == "Qty ↓":
            items.sort(key=lambda x: x.quantity, reverse=True)
        elif sort_key == "Price ↑":
            items.sort(key=lambda x: x.price)
        elif sort_key == "Price ↓":
            items.sort(key=lambda x: x.price, reverse=True)
        elif sort_key == "Value ↓":
            items.sort(key=lambda x: x.total_value(), reverse=True)

        return items

    def _load_table(self, items=None):
        for row in self.tree.get_children():
            self.tree.delete(row)

        items = items or self._get_sorted_filtered_items()
        status_labels = {
            "good":         "● Good",
            "moderate":     "◐ Moderate",
            "low":          "▲ Low",
            "out_of_stock": "✕ Out of Stock",
        }
        tag_map = {
            "good":         ("good", "odd_good"),
            "moderate":     ("moderate", "moderate"),
            "low":          ("low",  "low"),
            "out_of_stock": ("out",  "out"),
        }
        for idx, item in enumerate(items):
            st = item.stock_status()
            tags = (tag_map[st][idx % 2],)
            self.tree.insert("", "end", iid=item.item_id, tags=tags, values=(
                item.item_id,
                item.name,
                item.category,
                item.quantity,
                f"${item.price:,.2f}",
                f"${item.total_value():,.2f}",
                item.supplier or "—",
                item.min_stock,
                status_labels.get(st, st),
                item.last_updated,
            ))
        self.count_var.set(f"{len(items)} item{'s' if len(items) != 1 else ''} displayed")

    def _update_stats(self):
        s = self.manager.stats()
        self._stat_vars["total_items"].set(f"{s.get('total_items', 0):,}")
        self._stat_vars["total_units"].set(f"{s.get('total_units', 0):,}")
        self._stat_vars["total_value"].set(f"${s.get('total_value', 0):,.0f}")
        self._stat_vars["low_stock"].set(f"{s.get('low_stock', 0)}")
        self._stat_vars["out_of_stock"].set(f"{s.get('out_of_stock', 0)}")
        self._stat_vars["categories"].set(f"{s.get('categories', 0)}")
        self._update_alerts()

    def _update_alerts(self):
        alerts = self.manager.get_low_stock_items()
        self.alert_box.config(state="normal")
        self.alert_box.delete("1.0", "end")
        if not alerts:
            self.alert_box.insert("end", "No alerts. All stock levels OK.", "label")
        else:
            for item in alerts:
                if item.stock_status() == "out_of_stock":
                    self.alert_box.insert("end", f"✕ {item.name}\n", "critical")
                    self.alert_box.insert("end", f"   Out of stock!\n\n", "label")
                else:
                    self.alert_box.insert("end", f"▲ {item.name}\n", "low")
                    self.alert_box.insert("end", f"   Qty: {item.quantity} (min {item.min_stock})\n\n", "label")
        self.alert_box.config(state="disabled")

    # ── Events ─────────────────────────────────────────────────────────────────

    def _on_search(self):
        self._load_table()

    def _on_filter(self):
        self._load_table()

    def _refresh(self):
        self.manager.load_data()
        self._load_table()
        self._update_stats()
        self.status_var.set("Data refreshed.")

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select an item to delete.", parent=self)
            return
        item_id = sel[0]
        item = self.manager.get_item(item_id)
        if not item:
            return
        if not messagebox.askyesno("Confirm Delete",
                                   f"Delete '{item.name}' ({item_id})?\nThis cannot be undone.",
                                   parent=self):
            return
        ok, msg = self.manager.delete_item(item_id)
        if ok:
            self._load_table()
            self._update_stats()
            self.status_var.set(msg)
        else:
            messagebox.showerror("Error", msg, parent=self)

    # ── Dialogs ────────────────────────────────────────────────────────────────

    def _open_add_dialog(self):
        ItemDialog(self, "Add New Item", manager=self.manager,
                   on_save=self._after_save)

    def _open_edit_dialog(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select an item to edit.", parent=self)
            return
        item = self.manager.get_item(sel[0])
        if item:
            ItemDialog(self, "Edit Item", manager=self.manager,
                       item=item, on_save=self._after_save)

    def _after_save(self, msg):
        self._load_table()
        self._update_stats()
        self.status_var.set(msg)


 # ─────────────────────────────────────────────────────────────────────────────
class ItemDialog(tk.Toplevel):
    """Modal dialog for adding or editing an inventory item."""

    FIELDS = [
        ("Item Name *",    "name",     "entry"),
        ("Category *",     "category", "combo"),
        ("Quantity *",     "quantity", "entry"),
        ("Unit Price ($)*","price",    "entry"),
        ("Supplier",       "supplier", "entry"),
        ("Min Stock Level","min_stock","entry"),
    ]

    def __init__(self, parent, title, manager, on_save, item=None):
        super().__init__(parent)
        self.manager = manager
        self.item    = item        # None = add mode
        self.on_save = on_save

        self.title(title)
        self.configure(bg=C["bg"])
        self.resizable(False, False)
        self.grab_set()
        self.transient(parent)

        self._vars = {}
        self._build()

        # Centre over parent
        self.update_idletasks()
        px, py = parent.winfo_x(), parent.winfo_y()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        dw, dh = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{px + (pw-dw)//2}+{py + (ph-dh)//2}")

    def _build(self):
        # Title bar
        title_text = "Edit Item" if self.item else "Add New Item"
        tk.Frame(self, bg=C["accent"], height=3).pack(fill="x")
        header = tk.Frame(self, bg=C["panel"])
        header.pack(fill="x")
        tk.Label(header, text=title_text, font=("Helvetica", 14, "bold"),
                 fg=C["text"], bg=C["panel"], pady=14).pack(padx=20, anchor="w")

        form = tk.Frame(self, bg=C["bg"])
        form.pack(padx=24, pady=16)

        for row, (label, key, ftype) in enumerate(self.FIELDS):
            tk.Label(form, text=label, font=("Helvetica", 9),
                     fg=C["muted"], bg=C["bg"], anchor="w"
                     ).grid(row=row*2, column=0, sticky="w", pady=(8, 2))

            var = tk.StringVar()
            self._vars[key] = var

            if self.item:
                var.set(str(getattr(self.item, key, "")))

            if ftype == "combo":
                widget = ttk.Combobox(form, textvariable=var,
                                      values=CATEGORIES, style="Dark.TCombobox",
                                      width=34, font=("Helvetica", 10))
                if not self.item:
                    widget.set(CATEGORIES[0])
                    var.set(CATEGORIES[0])
            else:
                widget = tk.Entry(form, textvariable=var, width=36,
                                  font=("Courier", 10), bg=C["input_bg"],
                                  fg=C["text"], insertbackground=C["accent"],
                                  bd=0, relief="flat",
                                  highlightthickness=1,
                                  highlightbackground=C["border"],
                                  highlightcolor=C["accent"])
            widget.grid(row=row*2+1, column=0, sticky="ew", ipady=6)

        # Error label
        self.err_var = tk.StringVar()
        tk.Label(form, textvariable=self.err_var, fg=C["danger"],
                 bg=C["bg"], font=("Helvetica", 9), wraplength=320, anchor="w"
                 ).grid(row=len(self.FIELDS)*2, column=0, sticky="w", pady=(8, 0))

        # Buttons
        btn_row = tk.Frame(self, bg=C["bg"])
        btn_row.pack(fill="x", padx=24, pady=(0, 20))
        tk.Button(btn_row, text="Cancel", command=self.destroy,
                  bg=C["panel"], fg=C["muted"], font=("Helvetica", 9, "bold"),
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  activebackground=C["border"], activeforeground=C["text"]
                  ).pack(side="right", padx=(8, 0))
        tk.Button(btn_row, text="  Save Item  ", command=self._save,
                  bg=C["success"], fg=C["bg"], font=("Helvetica", 9, "bold"),
                  relief="flat", bd=0, padx=20, pady=8, cursor="hand2",
                  activebackground=C["accent"], activeforeground=C["bg"]
                  ).pack(side="right")

    def _save(self):
        v = {k: var.get().strip() for k, var in self._vars.items()}
        self.err_var.set("")

        if self.item:
            ok, msg = self.manager.update_item(
                self.item.item_id,
                name=v["name"], category=v["category"],
                quantity=v["quantity"], price=v["price"],
                supplier=v["supplier"], min_stock=v["min_stock"],
            )
        else:
            ok, msg, _ = self.manager.add_item(
                v["name"], v["category"], v["quantity"],
                v["price"], v["supplier"], v["min_stock"],
            )

        if ok:
            self.on_save(msg)
            self.destroy()
        else:
            self.err_var.set(f"⚠ {msg}")

# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = StockProApp()
    app.mainloop()