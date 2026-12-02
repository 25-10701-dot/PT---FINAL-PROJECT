import tkinter as tk
from tkinter import messagebox, ttk

# --- Modern Midnight & Rose-Quartz Design System ---
BG = "#070D19"            # Deepest Obsidian Navy
SURFACE = "#0F182A"       # Primary Card Surface
SURFACE_ALT = "#162238"   # Elevated Input / Header Surface
SURFACE_HOVER = "#1F304D" # Hover State
BORDER = "#253654"        # Subtle 1px Divider Border

ACCENT = "#F4A6C1"        # Signature Rose Pink
ACCENT_DARK = "#D97EA0"   # Pressed / Darker Rose
ACCENT_TEXT = "#070D19"   # High-contrast dark text on Rose

TEXT_PRIMARY = "#F8FAFC"  # Crisp Off-White
TEXT_MUTED = "#8A9BB8"    # Cool Slate Gray
TEXT_DIM = "#4E607F"      # Processed / Dimmed text

HIT_COLOR = "#34D399"     # Emerald Mint
HIT_BG = "#102E2A"        # Subtle Emerald Tint
FAULT_COLOR = "#FB7185"   # Coral Rose
FAULT_BG = "#331824"      # Subtle Crimson Tint
STEP_COLOR = "#FBBF24"    # Warm Amber


# --- Simulation Engines ---
def simulate_fifo(pages, frame_count):
    frames = []
    pointer = 0
    results = []
    hits = 0
    faults = 0

    for page in pages:
        if page in frames:
            status = "HIT"
            hits += 1
            reason = f"Page {page} found in Frame {frames.index(page) + 1} (no replacement)"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < frame_count:
                frames.append(page)
                reason = f"Loaded Page {page} into empty Frame {len(frames)}"
            else:
                evicted = frames[pointer]
                frames[pointer] = page
                reason = f"Evicted Page {evicted} (oldest in queue) → Frame {pointer + 1}"
                pointer = (pointer + 1) % frame_count

        results.append((page, frames.copy(), status, reason))

    return results, hits, faults, frames


def simulate_lru(pages, frame_count):
    frames = []
    last_used = {}
    results = []
    hits = 0
    faults = 0

    for i, page in enumerate(pages):
        if page in frames:
            status = "HIT"
            hits += 1
            reason = f"Page {page} hit in Frame {frames.index(page) + 1} (recency refreshed)"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < frame_count:
                frames.append(page)
                reason = f"Loaded Page {page} into empty Frame {len(frames)}"
            else:
                least_recent = min(frames, key=lambda p: last_used[p])
                index = frames.index(least_recent)
                frames[index] = page
                reason = (
                    f"Evicted Page {least_recent} (unused since step #{last_used[least_recent] + 1})"
                )

        last_used[page] = i
        results.append((page, frames.copy(), status, reason))

    return results, hits, faults, frames


def simulate_optimal(pages, frame_count):
    frames = []
    results = []
    hits = 0
    faults = 0

    for i, page in enumerate(pages):
        if page in frames:
            status = "HIT"
            hits += 1
            reason = f"Page {page} found in Frame {frames.index(page) + 1} (no replacement)"
        else:
            status = "FAULT"
            faults += 1
            if len(frames) < frame_count:
                frames.append(page)
                reason = f"Loaded Page {page} into empty Frame {len(frames)}"
            else:
                future = pages[i + 1 :]
                next_use = []
                for p in frames:
                    if p in future:
                        next_use.append(future.index(p))
                    else:
                        next_use.append(float("inf"))

                farthest = max(next_use)
                replace_index = next_use.index(farthest)
                evicted = frames[replace_index]
                frames[replace_index] = page

                if farthest == float("inf"):
                    reason = f"Evicted Page {evicted} (never referenced again)"
                else:
                    reason = f"Evicted Page {evicted} (next needed in {farthest + 1} steps)"

        results.append((page, frames.copy(), status, reason))

    return results, hits, faults, frames


class PageFlowGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PAGEFLOW | Visual Memory Management Lab")
        self.root.geometry("1180x820")
        self.root.minsize(960, 680)
        self.root.configure(bg=BG)

        self.algorithm = tk.StringVar(value="FIFO")
        self.pages = tk.StringVar(value="")
        self.frames = tk.StringVar(value="")

        self.parsed_pages = []
        self.full_results = []
        self.current_step = 0
        self.active_frame_count = 0

        self.setup_style()
        self.create_gui()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=SURFACE,
            foreground=TEXT_PRIMARY,
            fieldbackground=SURFACE,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
            relief="flat",
        )
        style.configure(
            "Treeview.Heading",
            background=SURFACE_ALT,
            foreground=ACCENT,
            font=("Segoe UI", 9, "bold"),
            padding=(10, 12),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "Treeview.Heading",
            background=[("active", SURFACE_HOVER)],
        )
        style.map(
            "Treeview",
            background=[("selected", "#233656")],
            foreground=[("selected", TEXT_PRIMARY)],
        )

        style.configure(
            "TCombobox",
            fieldbackground=SURFACE_ALT,
            background=SURFACE_ALT,
            foreground=TEXT_PRIMARY,
            arrowcolor=ACCENT,
            bordercolor=BORDER,
            lightcolor=SURFACE_ALT,
            darkcolor=SURFACE_ALT,
            padding=6,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", SURFACE_ALT)],
            foreground=[("readonly", TEXT_PRIMARY)],
            selectbackground=[("readonly", SURFACE_ALT)],
            selectforeground=[("readonly", TEXT_PRIMARY)],
        )

        # Custom dark scrollbar styling
        style.configure(
            "Vertical.TScrollbar",
            background=SURFACE_ALT,
            troughcolor=SURFACE,
            bordercolor=SURFACE,
            arrowcolor=TEXT_MUTED,
        )
        style.configure(
            "Horizontal.TScrollbar",
            background=SURFACE_ALT,
            troughcolor=SURFACE,
            bordercolor=SURFACE,
            arrowcolor=TEXT_MUTED,
        )

    def create_button(self, parent, text, command, bg_color, fg_color=TEXT_PRIMARY, hover_bg=SURFACE_HOVER):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg=fg_color,
            activebackground=hover_bg,
            activeforeground=fg_color,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=9,
        )
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg_color))
        return btn

    def create_bordered_panel(self, parent, pad_x=20, pad_y=16):
        outer = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        inner = tk.Frame(outer, bg=SURFACE, padx=pad_x, pady=pad_y)
        inner.pack(fill="both", expand=True)
        return outer, inner

    def create_gui(self):
        # --- Header ---
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(20, 12))

        brand_row = tk.Frame(header, bg=BG)
        brand_row.pack(fill="x")

        tk.Label(
            brand_row,
            text="PAGE REPLACEMENT",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 26, "bold"),
        ).pack(side="left")

        badge = tk.Label(
            brand_row,
            text="MEMORY LAB",
            bg=SURFACE_ALT,
            fg=ACCENT,
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
        )
        badge.pack(side="left", padx=12, pady=(6, 0))

        tk.Label(
            header,
            text="Interactive Virtual Memory & Page Replacement Visualizer",
            bg=BG,
            fg=TEXT_MUTED,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))

        # --- Configuration Panel ---
        config_outer, input_panel = self.create_bordered_panel(self.root, pad_x=20, pad_y=16)
        config_outer.pack(fill="x", padx=28, pady=4)

        fields = tk.Frame(input_panel, bg=SURFACE)
        fields.pack(fill="x")

        # Page String Input
        page_box = tk.Frame(fields, bg=SURFACE)
        page_box.pack(side="left", fill="x", expand=True, padx=(0, 16))

        tk.Label(
            page_box,
            text="PAGE REFERENCE STRING",
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(0, 5))

        entry_border = tk.Frame(page_box, bg=BORDER, padx=1, pady=1)
        entry_border.pack(fill="x")
        page_entry = tk.Entry(
            entry_border,
            textvariable=self.pages,
            bg=SURFACE_ALT,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT,
            relief="flat",
            font=("Consolas", 12),
        )
        page_entry.pack(fill="x", ipady=8, padx=8)
        page_entry.bind("<Return>", lambda e: self.run_simulation())

        # Frame Count Input
        frame_box = tk.Frame(fields, bg=SURFACE)
        frame_box.pack(side="left", padx=10)

        tk.Label(
            frame_box,
            text="FRAMES (1–10)",
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(0, 5))

        frame_border = tk.Frame(frame_box, bg=BORDER, padx=1, pady=1)
        frame_border.pack()
        tk.Entry(
            frame_border,
            textvariable=self.frames,
            bg=SURFACE_ALT,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT,
            relief="flat",
            justify="center",
            font=("Consolas", 12, "bold"),
            width=10,
        ).pack(ipady=8, padx=4)

        # Algorithm Selector
        algorithm_box = tk.Frame(fields, bg=SURFACE)
        algorithm_box.pack(side="left", padx=(10, 0))

        tk.Label(
            algorithm_box,
            text="REPLACEMENT POLICY",
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(0, 5))

        self.algorithm_combo = ttk.Combobox(
            algorithm_box,
            textvariable=self.algorithm,
            values=["FIFO", "LRU", "OPTIMAL"],
            state="readonly",
            width=15,
            font=("Segoe UI", 10, "bold"),
        )
        self.algorithm_combo.pack(ipady=4)

        # Divider Line
        tk.Frame(input_panel, bg=BORDER, height=1).pack(fill="x", pady=(14, 12))

        # Action Controls Row
        controls = tk.Frame(input_panel, bg=SURFACE)
        controls.pack(fill="x")

        self.algo_hint = tk.Label(
            controls,
            text="FIFO  •  Evicts the oldest page loaded into memory first.",
            bg=SURFACE,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        )
        self.algo_hint.pack(side="left")
        self.algorithm.trace_add("write", self.update_algo_hint)

        btn_group = tk.Frame(controls, bg=SURFACE)
        btn_group.pack(side="right")

        self.create_button(
            btn_group, "↺ RESET", self.reset_steps, SURFACE_ALT, TEXT_MUTED, SURFACE_HOVER
        ).pack(side="left", padx=3)

        self.create_button(
            btn_group, "◀ PREV", self.prev_step, SURFACE_ALT, TEXT_PRIMARY, SURFACE_HOVER
        ).pack(side="left", padx=3)

        self.create_button(
            btn_group, "NEXT STEP ▶", self.next_step, SURFACE_ALT, ACCENT, SURFACE_HOVER
        ).pack(side="left", padx=3)

        self.create_button(
            btn_group, "⚡ RUN ALL", self.run_simulation, ACCENT, ACCENT_TEXT, "#F8C2D6"
        ).pack(side="left", padx=(8, 4))

        self.create_button(
            btn_group, "📊 COMPARE ALL", self.compare_all, "#243757", TEXT_PRIMARY, "#314A73"
        ).pack(side="left", padx=(3, 0))

        # --- KPI Metric Cards ---
        stats = tk.Frame(self.root, bg=BG)
        stats.pack(fill="x", padx=24, pady=12)

        self.step_label = self.create_card(stats, "SIMULATION STEP", "0 / 0", ACCENT)
        self.hit_label = self.create_card(stats, "PAGE HITS", "0", HIT_COLOR)
        self.fault_label = self.create_card(stats, "PAGE FAULTS", "0", FAULT_COLOR)
        self.hit_ratio_label = self.create_card(stats, "HIT RATIO", "0.0%", HIT_COLOR)
        self.fault_ratio_label = self.create_card(stats, "FAULT RATIO", "0.0%", FAULT_COLOR)

        # --- Results & Visual Tape Panel ---
        res_outer, result_panel = self.create_bordered_panel(self.root, pad_x=18, pad_y=14)
        res_outer.pack(fill="both", expand=True, padx=28, pady=(0, 12))

        title_row = tk.Frame(result_panel, bg=SURFACE)
        title_row.pack(fill="x", pady=(0, 8))

        tk.Label(
            title_row,
            text="MEMORY FRAME TRACE",
            bg=SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        # Legend
        legend = tk.Frame(title_row, bg=SURFACE)
        legend.pack(side="left", padx=20)
        tk.Label(
            legend, text="● HIT (In RAM)", bg=SURFACE, fg=HIT_COLOR, font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=8)
        tk.Label(
            legend, text="● FAULT (Loaded / Evicted)", bg=SURFACE, fg=FAULT_COLOR, font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=8)

        self.status = tk.Label(
            title_row,
            text="● READY",
            bg=SURFACE_ALT,
            fg=ACCENT,
            font=("Segoe UI", 8, "bold"),
            padx=12,
            pady=5,
        )
        self.status.pack(side="right")

        # Visual Reference Tape Canvas
        self.tape_canvas = tk.Canvas(
            result_panel, bg=SURFACE_ALT, height=44, highlightthickness=1, highlightbackground=BORDER
        )
        self.tape_canvas.pack(fill="x", pady=(0, 10))
        self.tape_canvas.bind("<Configure>", lambda e: self.draw_reference_tape())
        self.draw_reference_tape()

        # Table Container
        table_frame = tk.Frame(result_panel, bg=SURFACE)
        table_frame.pack(fill="both", expand=True)

        self.table = ttk.Treeview(table_frame, show="headings")

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        self.table.pack(side="left", fill="both", expand=True)

        # Row Tag Styling (Alternating Zebra + Hit/Fault Colors)
        self.table.tag_configure("HIT_EVEN", foreground=HIT_COLOR, background=SURFACE)
        self.table.tag_configure("HIT_ODD", foreground=HIT_COLOR, background="#121D33")
        self.table.tag_configure("FAULT_EVEN", foreground=FAULT_COLOR, background=SURFACE)
        self.table.tag_configure("FAULT_ODD", foreground=FAULT_COLOR, background="#121D33")

        # --- Footer ---
        footer = tk.Frame(self.root, bg="#050912")
        footer.pack(fill="x", side="bottom")

        tk.Label(
            footer,
            text="PAGEFLOW  •  Press ENTER in the reference box to run  •  Use NEXT STEP ▶ to trace pointer movement",
            bg="#050912",
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
            pady=8,
        ).pack()

    def create_card(self, parent, title, value, accent_color):
        outer = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        outer.pack(side="left", fill="both", expand=True, padx=4)

        # Colored Top Accent Strip
        tk.Frame(outer, bg=accent_color, height=3).pack(fill="x")

        card = tk.Frame(outer, bg=SURFACE, padx=14, pady=10)
        card.pack(fill="both", expand=True)

        tk.Label(
            card, text=title, bg=SURFACE, fg=TEXT_MUTED, font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        number = tk.Label(
            card, text=value, bg=SURFACE, fg=accent_color, font=("Segoe UI", 19, "bold")
        )
        number.pack(anchor="w", pady=(2, 0))
        return number

    def draw_reference_tape(self):
        self.tape_canvas.delete("all")
        w = self.tape_canvas.winfo_width()
        if w <= 1:
            w = 1050

        if not self.parsed_pages:
            self.tape_canvas.create_text(
                w // 2,
                22,
                text="Enter a Page Reference String and Frame count above to visualize the memory tape",
                fill=TEXT_MUTED,
                font=("Segoe UI", 9, "italic"),
            )
            return

        box_w = 34
        gap = 6
        start_x = 14
        self.tape_canvas.create_text(
            start_x, 22, text="TAPE:", anchor="w", fill=TEXT_MUTED, font=("Segoe UI", 8, "bold")
        )
        offset_x = 58

        for idx, page in enumerate(self.parsed_pages):
            x1 = offset_x + idx * (box_w + gap)
            x2 = x1 + box_w
            if x2 > w - 15:
                self.tape_canvas.create_text(
                    x1 + 10, 22, text="...", fill=TEXT_MUTED, font=("Segoe UI", 10, "bold")
                )
                break

            if idx == self.current_step - 1:
                # Active Step Highlight
                fill_bg = ACCENT
                text_fg = ACCENT_TEXT
                outline_c = ACCENT
            elif idx < self.current_step - 1:
                # Already Processed
                fill_bg = SURFACE
                text_fg = TEXT_DIM
                outline_c = BORDER
            else:
                # Upcoming
                fill_bg = SURFACE_HOVER
                text_fg = TEXT_PRIMARY
                outline_c = BORDER

            self.tape_canvas.create_rectangle(
                x1, 8, x2, 36, fill=fill_bg, outline=outline_c, width=1
            )
            self.tape_canvas.create_text(
                (x1 + x2) // 2, 22, text=str(page), fill=text_fg, font=("Consolas", 10, "bold")
            )

    def update_algo_hint(self, *_):
        hints = {
            "FIFO": "FIFO  •  Evicts the oldest page loaded into memory first (First-In, First-Out).",
            "LRU": "LRU  •  Evicts the page that hasn't been accessed for the longest time.",
            "OPTIMAL": "OPTIMAL  •  Theoretical benchmark—evicts the page needed farthest in the future.",
        }
        self.algo_hint.config(text=hints.get(self.algorithm.get(), ""))

    def get_inputs(self):
        try:
            if not self.pages.get().strip():
                raise ValueError("Please enter a Page Reference String.")
            if not self.frames.get().strip():
                raise ValueError("Please enter the Number of Frames.")

            page_list = [int(x) for x in self.pages.get().replace(",", " ").split()]
            if not page_list:
                raise ValueError("Page Reference String cannot be empty.")

            frame_count = int(self.frames.get())
            if frame_count <= 0 or frame_count > 10:
                raise ValueError("Frame count must be between 1 and 10.")

            if any(page < 0 for page in page_list):
                raise ValueError("Page numbers cannot be negative.")

            return page_list, frame_count
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return None, None

    def compute_current_algorithm(self, pages, frame_count):
        algo = self.algorithm.get()
        if algo == "FIFO":
            return simulate_fifo(pages, frame_count)
        elif algo == "LRU":
            return simulate_lru(pages, frame_count)
        return simulate_optimal(pages, frame_count)

    def render_slice(self, step_count):
        visible = self.full_results[:step_count]
        frame_count = self.active_frame_count

        columns = (
            ["STEP", "PAGE"]
            + [f"FRAME {i + 1}" for i in range(frame_count)]
            + ["STATUS", "ACTION / REASON"]
        )

        self.table.delete(*self.table.get_children())
        self.table["columns"] = columns

        for col in columns:
            self.table.heading(col, text=col)
            if col == "ACTION / REASON":
                self.table.column(col, anchor="w", width=360, stretch=True)
            elif col in ("STEP", "PAGE", "STATUS"):
                self.table.column(col, anchor="center", width=80, stretch=False)
            else:
                self.table.column(col, anchor="center", width=88, stretch=False)

        hits = 0
        faults = 0
        last_item = None

        for idx, (page, frames, status, reason) in enumerate(visible, start=1):
            if status == "HIT":
                hits += 1
            else:
                faults += 1

            parity = "EVEN" if idx % 2 == 0 else "ODD"
            tag = f"{status}_{parity}"

            padded_frames = [str(f) for f in frames] + ["·"] * (frame_count - len(frames))
            row = [f"#{idx}", page] + padded_frames + [status, reason]
            last_item = self.table.insert("", "end", values=row, tags=(tag,))

        if last_item:
            self.table.see(last_item)

        total = hits + faults
        self.step_label.config(text=f"{step_count} / {len(self.full_results)}")
        self.hit_label.config(text=str(hits))
        self.fault_label.config(text=str(faults))
        self.hit_ratio_label.config(text=f"{(hits / total):.1%}" if total else "0.0%")
        self.fault_ratio_label.config(text=f"{(faults / total):.1%}" if total else "0.0%")
        self.draw_reference_tape()

    def prepare_simulation(self):
        pages, frame_count = self.get_inputs()
        if pages is None:
            return False
        results, _, _, _ = self.compute_current_algorithm(pages, frame_count)
        self.parsed_pages = pages
        self.full_results = results
        self.active_frame_count = frame_count
        return True

    def run_simulation(self):
        if not self.prepare_simulation():
            return
        self.current_step = len(self.full_results)
        self.render_slice(self.current_step)
        self.status.config(
            text=f"● {self.algorithm.get()} COMPLETED", bg=HIT_BG, fg=HIT_COLOR
        )

    def next_step(self):
        if not self.full_results or self.current_step >= len(self.full_results):
            if not self.prepare_simulation():
                return
            self.current_step = 0

        self.current_step += 1
        self.render_slice(self.current_step)
        self.status.config(
            text=f"● STEPPING ({self.algorithm.get()})", bg=SURFACE_ALT, fg=STEP_COLOR
        )

    def prev_step(self):
        if self.full_results and self.current_step > 1:
            self.current_step -= 1
            self.render_slice(self.current_step)

    def reset_steps(self):
        self.parsed_pages = []
        self.full_results = []
        self.current_step = 0
        self.table.delete(*self.table.get_children())
        self.step_label.config(text="0 / 0")
        self.hit_label.config(text="0")
        self.fault_label.config(text="0")
        self.hit_ratio_label.config(text="0.0%")
        self.fault_ratio_label.config(text="0.0%")
        self.status.config(text="● READY", bg=SURFACE_ALT, fg=ACCENT)
        self.draw_reference_tape()

    def compare_all(self):
        pages, frame_count = self.get_inputs()
        if pages is None:
            return

        algorithms = [
            ("FIFO", simulate_fifo),
            ("LRU", simulate_lru),
            ("OPTIMAL", simulate_optimal),
        ]

        comparison = []
        for name, func in algorithms:
            results, hits, faults, _ = func(pages, frame_count)
            comparison.append((name, results, hits, faults))

        min_faults = min(item[3] for item in comparison)
        best_algos = [item[0] for item in comparison if item[3] == min_faults]

        window = tk.Toplevel(self.root)
        window.title("PAGEFLOW | Algorithm Comparison & Analytics")
        window.geometry("740x540")
        window.configure(bg=BG)

        tk.Label(
            window,
            text="ALGORITHM BENCHMARK",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", padx=24, pady=(20, 2))

        tk.Label(
            window,
            text=f"Sequence: {len(pages)} refs  •  Frames: {frame_count}  •  Optimal Winner: {', '.join(best_algos)} ({min_faults} faults)",
            bg=BG,
            fg=HIT_COLOR,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=24, pady=(0, 14))

        tbl_outer, tbl_inner = self.create_bordered_panel(window, pad_x=2, pad_y=2)
        tbl_outer.pack(fill="x", padx=24)

        columns = ("Algorithm", "Hits", "Faults", "Hit Ratio", "Fault Ratio")
        table = ttk.Treeview(tbl_inner, columns=columns, show="headings", height=3)

        for col in columns:
            table.heading(col, text=col.upper())
            table.column(col, anchor="center", width=134)

        table.pack(fill="x")

        for name, _, hits, faults in comparison:
            total = hits + faults
            table.insert(
                "",
                "end",
                values=(name, hits, faults, f"{hits / total:.1%}", f"{faults / total:.1%}"),
            )

        # --- Visual Bar Chart Card ---
        chart_outer, chart_frame = self.create_bordered_panel(window, pad_x=16, pad_y=14)
        chart_outer.pack(fill="both", expand=True, padx=24, pady=18)

        tk.Label(
            chart_frame,
            text="HITS VS. FAULTS COMPARISON",
            bg=SURFACE,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        canvas = tk.Canvas(chart_frame, bg=SURFACE, highlightthickness=0, height=220)
        canvas.pack(fill="both", expand=True)

        max_val = max(len(pages), 1)
        bar_width = 46
        group_spacing = 215
        base_y = 180
        max_bar_h = 135

        # Subtle Horizontal Grid Lines
        for ratio in (0.25, 0.5, 0.75, 1.0):
            gy = base_y - int(max_bar_h * ratio)
            canvas.create_line(40, gy, 640, gy, fill=SURFACE_ALT, width=1, dash=(3, 3))

        for idx, (name, _, hits, faults) in enumerate(comparison):
            x_start = 85 + idx * group_spacing

            # Hit Bar
            hit_h = (hits / max_val) * max_bar_h
            canvas.create_rectangle(
                x_start, base_y - hit_h, x_start + bar_width, base_y, fill=HIT_COLOR, outline=""
            )
            canvas.create_text(
                x_start + bar_width / 2,
                base_y - hit_h - 11,
                text=f"{hits} Hits",
                fill=HIT_COLOR,
                font=("Segoe UI", 9, "bold"),
            )

            # Fault Bar
            fault_h = (faults / max_val) * max_bar_h
            canvas.create_rectangle(
                x_start + bar_width + 10,
                base_y - fault_h,
                x_start + bar_width * 2 + 10,
                base_y,
                fill=FAULT_COLOR,
                outline="",
            )
            canvas.create_text(
                x_start + bar_width * 1.5 + 10,
                base_y - fault_h - 11,
                text=f"{faults} Faults",
                fill=FAULT_COLOR,
                font=("Segoe UI", 9, "bold"),
            )

            # X-Axis Label
            canvas.create_text(
                x_start + bar_width + 5,
                base_y + 20,
                text=name,
                fill=TEXT_PRIMARY,
                font=("Segoe UI", 10, "bold"),
            )

        canvas.create_line(40, base_y, 640, base_y, fill=BORDER, width=2)


if __name__ == "__main__":
    root = tk.Tk()
    app = PageFlowGUI(root)
    root.mainloop()