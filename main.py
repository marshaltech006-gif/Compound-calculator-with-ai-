# main.py
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
import threading

from calculator_module import compound_interest
import db_handler
import ai_functions

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# Initialize DB
db_handler.create_table()

# ---------- Helpers ----------
def parse_float(s: str, name: str):
    try:
        # allow commas
        s_clean = s.replace(",", "").strip()
        v = float(Decimal(s_clean))
        return v
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid value for {name}: {s}")

# ---------- GUI ----------
class CompoundApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Compound Calculator — Minimal (Tkinter + SQLite + optional AI)")
        self.geometry("920x640")
        self.create_widgets()
        self.refresh_history()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(frm)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=6)

        right = ttk.Frame(frm)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Inputs
        ttk.Label(left, text="Principal (₹):").grid(row=0, column=0, sticky=tk.W)
        self.principal_var = tk.StringVar(value="10000")
        ttk.Entry(left, textvariable=self.principal_var, width=20).grid(row=0, column=1)

        ttk.Label(left, text="Annual Rate (%):").grid(row=1, column=0, sticky=tk.W)
        self.rate_var = tk.StringVar(value="7")
        ttk.Entry(left, textvariable=self.rate_var, width=20).grid(row=1, column=1)

        ttk.Label(left, text="Years:").grid(row=2, column=0, sticky=tk.W)
        self.years_var = tk.StringVar(value="10")
        ttk.Entry(left, textvariable=self.years_var, width=20).grid(row=2, column=1)

        ttk.Label(left, text="Compounds/Year:").grid(row=3, column=0, sticky=tk.W)
        self.n_var = tk.StringVar(value="12")
        ttk.Combobox(left, textvariable=self.n_var, values=["1","2","4","12","365"], width=18).grid(row=3, column=1)

        ttk.Label(left, text="Contribution per period (optional ₹):").grid(row=4, column=0, sticky=tk.W)
        self.contribution_var = tk.StringVar(value="0")
        ttk.Entry(left, textvariable=self.contribution_var, width=20).grid(row=4, column=1)

        # Buttons
        btn_calc = ttk.Button(left, text="Calculate", command=self.on_calculate)
        btn_calc.grid(row=5, column=0, columnspan=2, pady=(10,4), sticky="ew")

        btn_save = ttk.Button(left, text="Save to DB", command=self.on_save)
        btn_save.grid(row=6, column=0, columnspan=2, pady=4, sticky="ew")

        btn_ai = ttk.Button(left, text="AI Explain", command=self.on_ai_explain)
        btn_ai.grid(row=7, column=0, columnspan=2, pady=4, sticky="ew")

        btn_plot = ttk.Button(left, text="Plot Growth (preview)", command=self.on_plot)
        btn_plot.grid(row=8, column=0, columnspan=2, pady=(4,12), sticky="ew")

        # Results
        ttk.Label(left, text="Result:").grid(row=9, column=0, sticky=tk.W)
        self.result_text = tk.Text(left, width=36, height=12, wrap=tk.WORD)
        self.result_text.grid(row=10, column=0, columnspan=2, pady=(4,0))

        # Right: History + plot
        history_label = ttk.Label(right, text="History (most recent):")
        history_label.pack(anchor=tk.W)

        cols = ("id","principal","rate","years","n","contrib","final","created")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.column("id", width=40)
        self.tree.column("principal", width=80)
        self.tree.column("rate", width=60)
        self.tree.column("years", width=60)
        self.tree.column("n", width=60)
        self.tree.column("contrib", width=80)
        self.tree.column("final", width=100)
        self.tree.column("created", width=150)
        self.tree.pack(fill=tk.X)

        btn_row = ttk.Frame(right)
        btn_row.pack(fill=tk.X, pady=6)
        ttk.Button(btn_row, text="Refresh", command=self.refresh_history).pack(side=tk.LEFT)
        ttk.Button(btn_row, text="Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_row, text="Load to Inputs", command=self.load_selected).pack(side=tk.LEFT)

        # Plot canvas area
        canvas_frame = ttk.LabelFrame(right, text="Growth Chart")
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=6)

        self.fig, self.ax = plt.subplots(figsize=(5,3))
        self.canvas = FigureCanvasTkAgg(self.fig, master=canvas_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_calculate(self):
        try:
            p = parse_float(self.principal_var.get(), "Principal")
            r = parse_float(self.rate_var.get(), "Rate")
            y = parse_float(self.years_var.get(), "Years")
            n = int(parse_float(self.n_var.get(), "n"))
            contrib = parse_float(self.contribution_var.get(), "Contribution")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return

        try:
            final, interest = compound_interest(p, r, y, n, contrib)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        self.current = {
            "principal": p, "rate": r, "years": y, "n": n, "contribution": contrib,
            "final": final, "interest": interest
        }
        self.show_result(f"Final amount: ₹{final:,.2f}\nTotal interest: ₹{interest:,.2f}")

    def show_result(self, text: str):
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, text)

    def on_save(self):
        if not hasattr(self, "current"):
            messagebox.showinfo("No data", "Calculate first.")
            return
        cur = self.current
        rowid = db_handler.insert_calculation(cur["principal"], cur["rate"], cur["years"], cur["n"], cur["contribution"], cur["final"])
        messagebox.showinfo("Saved", f"Saved as id {rowid}")
        self.refresh_history()

    def on_ai_explain(self):
        if not hasattr(self, "current"):
            messagebox.showinfo("No data", "Calculate first.")
            return

        # Run AI call in a thread to avoid freezing UI
        def worker():
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, "Generating explanation (may use OpenAI if configured)...\n")
            cur = self.current
            txt = ai_functions.ai_explain(cur["principal"], cur["rate"], cur["years"], cur["n"], cur["contribution"], cur["final"], cur["interest"])
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, txt)

        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def refresh_history(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = db_handler.fetch_all(200)
        for row in rows:
            # id, principal, rate, years, n, contribution, final_amount, created_at
            self.tree.insert("", tk.END, values=(row[0], f"₹{row[1]:,.0f}", f"{row[2]:.2f}%", f"{row[3]}", row[4], f"₹{row[5]:.2f}", f"₹{row[6]:,.2f}", row[7]))

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a row first.")
            return
        item = sel[0]
        vals = self.tree.item(item)["values"]
        rowid = vals[0]
        if messagebox.askyesno("Confirm", f"Delete row id {rowid}?"):
            db_handler.delete_by_id(rowid)
            self.refresh_history()

    def load_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a row first.")
            return
        vals = self.tree.item(sel[0])["values"]
        # id, principal, rate, years, n, contrib, final, created
        try:
            # strip rupee and commas
            p = float(str(vals[1]).replace("₹","").replace(",",""))
            r = float(str(vals[2]).replace("%",""))
            y = float(vals[3])
            n = int(vals[4])
            c = float(str(vals[5]).replace("₹","").replace(",",""))
        except Exception as e:
            messagebox.showerror("Parse error", str(e))
            return
        self.principal_var.set(str(p))
        self.rate_var.set(str(r))
        self.years_var.set(str(y))
        self.n_var.set(str(n))
        self.contribution_var.set(str(c))
        messagebox.showinfo("Loaded", "Loaded values into inputs. Press Calculate.")

    def on_plot(self):
        # Plot value growth across time (yearly).
        try:
            p = parse_float(self.principal_var.get(), "Principal")
            r = parse_float(self.rate_var.get(), "Rate")
            y = parse_float(self.years_var.get(), "Years")
            n = int(parse_float(self.n_var.get(), "n"))
            contrib = parse_float(self.contribution_var.get(), "Contribution")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return

        years_int = max(1, int(max(1, round(y))))
        years_list = [i for i in range(0, years_int + 1)]
        values = []
        for t in years_list:
            amount, _ = compound_interest(p, r, t, n, contrib)
            values.append(amount)

        self.ax.clear()
        self.ax.plot(years_list, values, marker="o", linestyle="-", color="#2a9d8f")
        self.ax.set_xlabel("Years")
        self.ax.set_ylabel("Amount (₹)")
        self.ax.set_title("Projected growth over time")
        self.ax.grid(True, linestyle="--", alpha=0.5)
        self.canvas.draw()

def parse_float(s: str, name: str):
    try:
        s_clean = s.replace(",", "").strip()
        return float(s_clean)
    except Exception:
        raise ValueError(f"Invalid {name}: {s}")

if __name__ == "__main__":
    app = CompoundApp()
    app.mainloop()
