"""
LOST & FOUND MANAGEMENT SYSTEM
Tkinter desktop edition
--------------------------------
Preserves the original CSV format and all six original features:
1. Report lost item
2. Report found item
3. View all records
4. Search records
5. Find possible matches
6. Delete a record

Run:
    python lost_and_found_tkinter.py

The app reads/writes records.csv in the same directory as this script.
"""

import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
# Prefer the CSV beside this script. If it is not there, also check the
# directory from which Python was launched (common when running from an IDE).
SCRIPT_CSV = os.path.join(APP_DIR, "records.csv")
CWD_CSV = os.path.join(os.getcwd(), "records.csv")
FILE_NAME = SCRIPT_CSV if os.path.exists(SCRIPT_CSV) else CWD_CSV
FIELDS = ["id", "status", "name", "category", "location", "date", "description"]

# Original matching score rules
SCORE_NAME = 2
SCORE_CATEGORY = 1
SCORE_LOCATION = 1
MIN_SCORE = 2

# Palette
BG = "#F4F7FB"
SIDEBAR = "#17243A"
SIDEBAR_ACTIVE = "#263A59"
PRIMARY = "#2864DC"
PRIMARY_HOVER = "#1F53BC"
TEXT = "#17243A"
MUTED = "#718096"
WHITE = "#FFFFFF"
BORDER = "#E4EAF2"
GREEN = "#16845B"
GREEN_BG = "#E7F6EF"
RED = "#D94B55"
RED_BG = "#FCEBED"
AMBER = "#A96A12"
AMBER_BG = "#FFF4DF"


def load_records():
    """Load existing CSV records without changing their schema."""
    records = []
    if not os.path.exists(FILE_NAME):
        return records
    try:
        with open(FILE_NAME, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                # Keep older/partially filled CSV rows safe to display.
                records.append({field: row.get(field, "") or "" for field in FIELDS})
    except (OSError, csv.Error) as err:
        messagebox.showerror("Storage error", f"Could not read records.csv:\n{err}")
    return records


def save_records(records):
    """Save records using the original CSV column order."""
    try:
        with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(records)
        return True
    except OSError as err:
        messagebox.showerror("Storage error", f"Could not save records.csv:\n{err}")
        return False


def next_id(records):
    ids = [int(r["id"]) for r in records if str(r.get("id", "")).isdigit()]
    return max(ids) + 1 if ids else 1


def match_score(lost, found):
    """Original rule-based score: name=2, category=1, location=1."""
    score = 0
    if lost["name"].strip().lower() == found["name"].strip().lower():
        score += SCORE_NAME
    if lost["category"] and lost["category"].strip().lower() == found["category"].strip().lower():
        score += SCORE_CATEGORY
    if lost["location"].strip().lower() == found["location"].strip().lower():
        score += SCORE_LOCATION
    return score


class LostFoundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lost & Found | Management System")
        self.geometry("1220x760")
        self.minsize(1000, 650)
        self.configure(bg=BG)

        self.records = load_records()
        self.current_page = "Dashboard"
        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="All")
        self._setup_style()
        self._build_shell()
        self.show_page("Dashboard")

    # ------------------------------ styling and shell
    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#F0F4F9",
            foreground="#53627A",
            font=("Segoe UI Semibold", 9),
            relief="flat",
            padding=(10, 12),
        )
        style.map("Treeview", background=[("selected", "#E8F0FF")],
                  foreground=[("selected", TEXT)])
        style.map("Treeview.Heading", background=[("active", "#E8EEF6")])

        style.configure("Vertical.TScrollbar", background="#DCE4EF",
                        troughcolor=WHITE, bordercolor=WHITE, arrowcolor=MUTED)

    def _build_shell(self):
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(28, 34))
        tk.Label(brand, text="◈", bg=SIDEBAR, fg="#72A2FF",
                 font=("Segoe UI", 27, "bold")).pack(side="left")
        brand_text = tk.Frame(brand, bg=SIDEBAR)
        brand_text.pack(side="left", padx=(10, 0))
        tk.Label(brand_text, text="LOST & FOUND", bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(brand_text, text="MANAGEMENT SYSTEM", bg=SIDEBAR, fg="#9BAAC0",
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))

        tk.Label(self.sidebar, text="WORKSPACE", bg=SIDEBAR, fg="#8292AA",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(0, 10))

        self.nav_buttons = {}
        for label, symbol in [
            ("Dashboard", "▦"),
            ("All Records", "▤"),
            ("Report Lost", "＋"),
            ("Report Found", "＋"),
            ("Find Matches", "⌕"),
        ]:
            self._nav_button(label, symbol)

        bottom = tk.Frame(self.sidebar, bg=SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=20, pady=22)
        tk.Frame(bottom, bg="#34445D", height=1).pack(fill="x", pady=(0, 14))
        tk.Label(bottom, text="CSV STORAGE", bg=SIDEBAR, fg="#9BAAC0",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(bottom, text="records.csv", bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))
        tk.Label(bottom, text="Local data file", bg=SIDEBAR, fg="#8292AA",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 0))

        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        self.topbar = tk.Frame(self.main, bg=WHITE, height=70,
                               highlightthickness=1, highlightbackground=BORDER)
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)
        self.page_title = tk.Label(self.topbar, text="Dashboard", bg=WHITE, fg=TEXT,
                                   font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=30)
        self.topbar_right = tk.Frame(self.topbar, bg=WHITE)
        self.topbar_right.pack(side="right", padx=28)
        tk.Label(self.topbar_right, text="●", bg=WHITE, fg=GREEN,
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 7))
        tk.Label(self.topbar_right, text="System ready", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left")

        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=30, pady=26)

    def _nav_button(self, label, symbol):
        button = tk.Button(
            self.sidebar, text=f"  {symbol}     {label}", anchor="w",
            bg=SIDEBAR, fg="#C2CDDD", activebackground=SIDEBAR_ACTIVE,
            activeforeground=WHITE, relief="flat", bd=0,
            font=("Segoe UI", 10), padx=20, pady=13,
            command=lambda name=label: self.show_page(name),
            cursor="hand2",
        )
        button.pack(fill="x", padx=12, pady=2)
        self.nav_buttons[label] = button

    def _set_active_nav(self, page):
        for name, button in self.nav_buttons.items():
            active = name == page or (page == "All Records" and name == "All Records")
            button.configure(bg=SIDEBAR_ACTIVE if active else SIDEBAR,
                             fg=WHITE if active else "#C2CDDD")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_page(self, page):
        self.current_page = page
        self.page_title.configure(text=page)
        self._set_active_nav(page)
        self._clear_content()

        if page == "Dashboard":
            self._dashboard()
        elif page == "All Records":
            self._records_page()
        elif page == "Report Lost":
            self._report_page("lost")
        elif page == "Report Found":
            self._report_page("found")
        elif page == "Find Matches":
            self._matches_page()

    # ------------------------------ reusable UI helpers
    def _section_heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 0))

    def _card(self, parent, padx=18, pady=16):
        return tk.Frame(parent, bg=WHITE, highlightthickness=1,
                        highlightbackground=BORDER, padx=padx, pady=pady)

    def _button(self, parent, text, command, primary=True):
        return tk.Button(
            parent, text=text, command=command, cursor="hand2",
            bg=PRIMARY if primary else WHITE,
            fg=WHITE if primary else TEXT,
            activebackground=PRIMARY_HOVER if primary else "#F1F4F8",
            activeforeground=WHITE if primary else TEXT,
            relief="flat", bd=0, padx=17, pady=10,
            font=("Segoe UI", 9, "bold" if primary else "normal"),
        )

    def _label(self, parent, text):
        tk.Label(parent, text=text, bg=WHITE, fg="#53627A",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 6))

    def _entry(self, parent, variable=None, placeholder=None):
        entry = tk.Entry(parent, textvariable=variable, bg="#FAFBFD", fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=PRIMARY, font=("Segoe UI", 10))
        entry.pack(fill="x", ipady=10)
        if placeholder:
            entry.insert(0, placeholder)
        return entry

    def _status_tag(self, parent, status):
        color, background = (RED, RED_BG) if status == "lost" else (GREEN, GREEN_BG)
        return tk.Label(parent, text=status.upper(), bg=background, fg=color,
                        font=("Segoe UI", 8, "bold"), padx=9, pady=4)

    # ------------------------------ dashboard
    def _dashboard(self):
        self._section_heading(self.content, "Overview",
                              "A quick look at reported lost and found belongings.")
        total = len(self.records)
        lost = sum(r["status"] == "lost" for r in self.records)
        found = sum(r["status"] == "found" for r in self.records)

        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x", pady=(20, 20))
        for title, value, note, accent in [
            ("TOTAL REPORTS", total, "All submitted records", PRIMARY),
            ("LOST ITEMS", lost, "Items reported missing", RED),
            ("FOUND ITEMS", found, "Items waiting to be claimed", GREEN),
        ]:
            card = self._card(stats, 18, 17)
            card.pack(side="left", fill="both", expand=True, padx=(0, 14))
            tk.Label(card, text=title, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, text=str(value), bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 27, "bold")).pack(anchor="w", pady=(8, 1))
            tk.Label(card, text=note, bg=WHITE, fg=accent,
                     font=("Segoe UI", 8)).pack(anchor="w")

        quick = self._card(self.content)
        quick.pack(fill="x", pady=(0, 18))
        tk.Label(quick, text="Quick actions", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(quick, text="Create a report or check whether a lost item has a possible match.",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 14))
        actions = tk.Frame(quick, bg=WHITE)
        actions.pack(anchor="w")
        self._button(actions, "+  Report lost item", lambda: self.show_page("Report Lost")).pack(side="left", padx=(0, 9))
        self._button(actions, "+  Report found item", lambda: self.show_page("Report Found"), False).pack(side="left", padx=(0, 9))
        self._button(actions, "Find possible matches", lambda: self.show_page("Find Matches"), False).pack(side="left")

        recent_card = self._card(self.content, 0, 0)
        recent_card.pack(fill="both", expand=True)
        heading = tk.Frame(recent_card, bg=WHITE)
        heading.pack(fill="x", padx=18, pady=15)
        tk.Label(heading, text="Recent reports", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Button(heading, text="View all  →", command=lambda: self.show_page("All Records"),
                  bg=WHITE, fg=PRIMARY, activebackground=WHITE, relief="flat",
                  font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="right")

        recent = sorted(self.records, key=lambda r: (r["date"], int(r["id"]) if r["id"].isdigit() else 0),
                        reverse=True)[:5]
        if not recent:
            tk.Label(recent_card, text="No reports yet. Add your first lost or found item.",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=18)
        else:
            self._make_tree(recent_card, recent, compact=True)

    # ------------------------------ records and search
    def _records_page(self):
        self._section_heading(self.content, "All records",
                              "Browse, search, filter, and manage every reported item.")
        toolbar = tk.Frame(self.content, bg=BG)
        toolbar.pack(fill="x", pady=(18, 14))

        search = tk.Entry(toolbar, textvariable=self.search_var, bg=WHITE, fg=TEXT,
                          relief="flat", highlightthickness=1,
                          highlightbackground=BORDER, highlightcolor=PRIMARY,
                          font=("Segoe UI", 10))
        search.pack(side="left", fill="x", expand=True, ipady=10)
        search.insert(0, "Search name, category, location or description...")
        search.bind("<FocusIn>", lambda e: self._clear_search_hint(search))
        search.bind("<KeyRelease>", lambda e: self._refresh_records_tree())
        filter_box = ttk.Combobox(toolbar, textvariable=self.filter_var,
                                  values=["All", "Lost", "Found"], state="readonly",
                                  width=12, font=("Segoe UI", 9))
        filter_box.pack(side="left", padx=(10, 0), ipady=5)
        filter_box.bind("<<ComboboxSelected>>", lambda e: self._refresh_records_tree())
        self._button(toolbar, "+  New lost", lambda: self.show_page("Report Lost")).pack(side="left", padx=(10, 0))
        self._button(toolbar, "+  New found", lambda: self.show_page("Report Found"), False).pack(side="left", padx=(8, 0))

        self.records_card = self._card(self.content, 0, 0)
        self.records_card.pack(fill="both", expand=True)
        self.records_count_label = tk.Label(
            self.records_card, text="", bg=WHITE, fg=MUTED,
            font=("Segoe UI", 8)
        )
        self.records_count_label.pack(anchor="w", padx=16, pady=(12, 0))
        self.records_tree_holder = tk.Frame(self.records_card, bg=WHITE)
        self.records_tree_holder.pack(fill="both", expand=True, padx=12, pady=8)
        self._refresh_records_tree()

    def _clear_search_hint(self, entry):
        if entry.get() == "Search name, category, location or description...":
            entry.delete(0, "end")

    def _refresh_records_tree(self):
        if not hasattr(self, "records_tree_holder") or not self.records_tree_holder.winfo_exists():
            return
        for child in self.records_tree_holder.winfo_children():
            child.destroy()

        keyword = self.search_var.get().strip().lower()
        if keyword == "search name, category, location or description...":
            keyword = ""
        selected = self.filter_var.get().lower()
        rows = []
        for record in self.records:
            if selected in ("lost", "found") and record["status"] != selected:
                continue
            searchable = " ".join(record.get(k, "") for k in
                                  ("name", "category", "location", "description")).lower()
            if keyword and keyword not in searchable:
                continue
            rows.append(record)
        self.records_count_label.configure(
            text=f"Showing {len(rows)} of {len(self.records)} record(s)"
        )
        self._make_tree(self.records_tree_holder, rows, compact=False)

    def _make_tree(self, parent, records, compact=False):
        columns = ("id", "status", "name", "category", "location", "date")
        tree = ttk.Treeview(parent, columns=columns, show="headings",
                            height=5 if compact else 14)
        headings = {
            "id": ("ID", 55), "status": ("STATUS", 85), "name": ("ITEM NAME", 180),
            "category": ("CATEGORY", 130), "location": ("LOCATION", 170),
            "date": ("DATE REPORTED", 120),
        }
        for col, (heading, width) in headings.items():
            tree.heading(col, text=heading)
            tree.column(col, width=width, minwidth=50, anchor="w")
        tree.tag_configure("lost", foreground=RED)
        tree.tag_configure("found", foreground=GREEN)
        for r in records:
            tree.insert("", "end",
                        values=(r["id"], r["status"].upper(), r["name"].title(),
                                r["category"].title() or "—", r["location"].title(), r["date"]),
                        tags=(r["status"],))
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if not compact:
            # Keep the action bar outside the table's scrollable area so it
            # remains visible even when the records list is long.
            footer = tk.Frame(parent, bg=WHITE)
            footer.pack(fill="x", side="bottom", pady=(8, 0))
            tk.Label(footer, text=f"{len(records)} record(s) in this view",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(side="left")
            self._button(
                footer, "Delete selected",
                lambda: self._delete_selected(tree), False
            ).pack(side="right")
            self._button(
                footer, "View details",
                lambda: self._view_selected(tree), False
            ).pack(side="right", padx=(0, 8))
            tree.bind("<Double-1>", lambda event: self._view_selected(tree))
        return tree

    def _selected_record(self, tree):
        selection = tree.selection()
        if not selection:
            messagebox.showinfo("Select a record", "Please select a record first.")
            return None
        values = tree.item(selection[0], "values")
        return next((r for r in self.records if r["id"] == str(values[0])), None)

    def _view_selected(self, tree):
        record = self._selected_record(tree)
        if record:
            self._details_dialog(record)

    def _details_dialog(self, record):
        dialog = tk.Toplevel(self)
        dialog.title(f"Record #{record['id']} details")
        dialog.configure(bg=WHITE)
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        body = tk.Frame(dialog, bg=WHITE, padx=26, pady=22)
        body.pack(fill="both", expand=True)
        top = tk.Frame(body, bg=WHITE)
        top.pack(fill="x")
        tk.Label(top, text=record["name"].title(), bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 17, "bold")).pack(side="left")
        self._status_tag(top, record["status"]).pack(side="right")
        tk.Label(body, text=f"Record ID  #{record['id']}", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 16))
        for label, key in [("CATEGORY", "category"), ("LOCATION", "location"),
                           ("DATE", "date"), ("DESCRIPTION", "description")]:
            tk.Label(body, text=label, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(8, 3))
            tk.Label(body, text=record[key].title() if key != "description" else (record[key] or "No description provided."),
                     bg=WHITE, fg=TEXT, justify="left", wraplength=400,
                     font=("Segoe UI", 10)).pack(anchor="w")
        self._button(body, "Close", dialog.destroy).pack(anchor="e", pady=(20, 0))

    def _delete_selected(self, tree):
        record = self._selected_record(tree)
        if not record:
            return
        if not messagebox.askyesno("Confirm deletion",
                                   f"Delete record #{record['id']} ({record['name'].title()})?\n\nThis cannot be undone."):
            return
        self.records.remove(record)
        if save_records(self.records):
            self._refresh_records_tree()
            messagebox.showinfo("Deleted", "Record deleted successfully.")

    # ------------------------------ report form
    def _report_page(self, status):
        title = "Report a lost item" if status == "lost" else "Report a found item"
        subtitle = ("Tell us what you lost. The details will help identify possible matches."
                    if status == "lost" else
                    "Enter the details of the item you found so its owner can be identified.")
        self._section_heading(self.content, title, subtitle)

        card = self._card(self.content, 26, 22)
        card.pack(fill="x", pady=(20, 0))
        tk.Label(card, text="ITEM INFORMATION", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        form = tk.Frame(card, bg=WHITE)
        form.pack(fill="x", pady=(4, 0))
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        variables = {}
        fields = [
            ("Item name *", "name", 0, 0),
            ("Category", "category", 0, 1),
            ("Location *", "location", 1, 0),
            ("Date (YYYY-MM-DD)", "date", 1, 1),
        ]
        for label, key, row, col in fields:
            cell = tk.Frame(form, bg=WHITE)
            cell.grid(row=row, column=col, sticky="ew",
                      padx=(0, 18) if col == 0 else (0, 0),
                      pady=(8, 4))
            tk.Label(cell, text=label, bg=WHITE, fg="#53627A",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 6))
            var = tk.StringVar()
            variables[key] = var
            entry = tk.Entry(cell, textvariable=var, bg="#FAFBFD", fg=TEXT,
                             relief="flat", highlightthickness=1,
                             highlightbackground=BORDER, highlightcolor=PRIMARY,
                             font=("Segoe UI", 10))
            entry.pack(fill="x", ipady=10)
            if key == "date":
                var.set(datetime.now().strftime("%Y-%m-%d"))

        desc_frame = tk.Frame(form, bg=WHITE)
        desc_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        tk.Label(desc_frame, text="Short description", bg=WHITE, fg="#53627A",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 6))
        description = tk.Text(desc_frame, height=4, wrap="word", bg="#FAFBFD",
                              fg=TEXT, relief="flat", highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=PRIMARY,
                              font=("Segoe UI", 10), padx=10, pady=9)
        description.pack(fill="x")

        tk.Label(card, text="* Required fields", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(12, 0))

        buttons = tk.Frame(card, bg=WHITE)
        buttons.pack(fill="x", pady=(20, 0))

        def submit():
            name = variables["name"].get().strip()
            location = variables["location"].get().strip()
            date_value = variables["date"].get().strip()
            if not name or not location:
                messagebox.showwarning("Missing information",
                                       "Item name and location are required.", parent=dialog_parent)
                return
            try:
                datetime.strptime(date_value, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Invalid date",
                                       "Enter the date in YYYY-MM-DD format.", parent=dialog_parent)
                return
            record = {
                "id": str(next_id(self.records)),
                "status": status,
                "name": name.lower(),
                "category": variables["category"].get().strip().lower(),
                "location": location.lower(),
                "date": date_value,
                "description": description.get("1.0", "end").strip(),
            }
            self.records.append(record)
            if save_records(self.records):
                messagebox.showinfo("Report saved",
                                    f"{status.title()} item added successfully.\nRecord ID: {record['id']}",
                                    parent=dialog_parent)
                self.show_page("All Records")

        dialog_parent = self
        self._button(buttons, "Save report", submit).pack(side="right")
        self._button(buttons, "Clear form", lambda: self._clear_report_form(variables, description, status),
                     False).pack(side="right", padx=(0, 9))

    def _clear_report_form(self, variables, description, status):
        for key, var in variables.items():
            var.set(datetime.now().strftime("%Y-%m-%d") if key == "date" else "")
        description.delete("1.0", "end")

    # ------------------------------ matching
    def _matches_page(self):
        self._section_heading(self.content, "Find possible matches",
                              "Compare a lost report against found reports using the original scoring rules.")
        lost_items = [r for r in self.records if r["status"] == "lost"]
        found_items = [r for r in self.records if r["status"] == "found"]

        if not lost_items:
            self._empty_state("No lost items recorded yet.",
                              "Report a lost item first to start matching.",
                              "Report lost item", lambda: self.show_page("Report Lost"))
            return
        if not found_items:
            self._empty_state("No found items recorded yet.",
                              "Once someone reports a found item, possible matches will appear here.",
                              "Report found item", lambda: self.show_page("Report Found"))
            return

        panel = self._card(self.content, 22, 20)
        panel.pack(fill="x", pady=(20, 14))
        tk.Label(panel, text="SELECT A LOST ITEM", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        options = [f"#{r['id']}  •  {r['name'].title()}  —  {r['location'].title()}"
                   for r in lost_items]
        selected = tk.StringVar(value=options[0])
        combo = ttk.Combobox(panel, textvariable=selected, values=options,
                             state="readonly", font=("Segoe UI", 10))
        combo.pack(fill="x", pady=(8, 13), ipady=5)

        result_holder = tk.Frame(self.content, bg=BG)
        result_holder.pack(fill="both", expand=True)

        def run_match():
            for child in result_holder.winfo_children():
                child.destroy()
            index = options.index(selected.get())
            lost = lost_items[index]
            scored = [(match_score(lost, found), found) for found in found_items]
            scored = [(score, found) for score, found in scored if score >= MIN_SCORE]
            scored.sort(key=lambda pair: pair[0], reverse=True)

            header = self._card(result_holder, 18, 15)
            header.pack(fill="x", pady=(0, 12))
            tk.Label(header, text=f"Possible matches for “{lost['name'].title()}”",
                     bg=WHITE, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w")
            tk.Label(header, text=f"Lost report #{lost['id']}  •  {len(scored)} possible match(es)",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))

            if not scored:
                empty = self._card(result_holder)
                empty.pack(fill="x")
                tk.Label(empty, text="No possible matches found yet.",
                         bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")
                return

            for score, found in scored:
                result = self._card(result_holder, 18, 14)
                result.pack(fill="x", pady=(0, 9))
                left = tk.Frame(result, bg=WHITE)
                left.pack(side="left", fill="x", expand=True)
                tk.Label(left, text=found["name"].title(), bg=WHITE, fg=TEXT,
                         font=("Segoe UI", 11, "bold")).pack(anchor="w")
                tk.Label(left, text=f"{found['category'].title() or 'Uncategorised'}  •  {found['location'].title()}  •  {found['date']}",
                         bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))
                right = tk.Frame(result, bg=WHITE)
                right.pack(side="right", padx=(10, 0))
                tk.Label(right, text=f"{score}/4", bg=GREEN_BG if score >= 3 else AMBER_BG,
                         fg=GREEN if score >= 3 else AMBER,
                         font=("Segoe UI", 11, "bold"), padx=12, pady=6).pack()
                tk.Label(right, text="MATCH SCORE", bg=WHITE, fg=MUTED,
                         font=("Segoe UI", 7, "bold")).pack(pady=(4, 0))
                tk.Button(result, text="Details", command=lambda r=found: self._details_dialog(r),
                          bg=WHITE, fg=PRIMARY, relief="flat", cursor="hand2",
                          font=("Segoe UI", 9, "bold")).pack(side="right", padx=12)

        self._button(panel, "Find matches", run_match).pack(anchor="e")

        rules = self._card(self.content, 18, 13)
        rules.pack(fill="x", pady=(8, 0))
        tk.Label(rules, text="SCORING RULES", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(rules, text="Exact name: 2 points     •     Same category: 1 point     •     Same location: 1 point     •     Minimum score: 2",
                 bg=WHITE, fg=TEXT, font=("Segoe UI", 9)).pack(anchor="w", pady=(7, 0))

    def _empty_state(self, title, subtitle, button_text, command):
        card = self._card(self.content, 25, 28)
        card.pack(fill="x", pady=(22, 0))
        tk.Label(card, text="⌕", bg=WHITE, fg=PRIMARY,
                 font=("Segoe UI", 28)).pack(anchor="w")
        tk.Label(card, text=title, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(8, 0))
        tk.Label(card, text=subtitle, bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 15))
        self._button(card, button_text, command).pack(anchor="w")


if __name__ == "__main__":
    app = LostFoundApp()
    app.mainloop()
