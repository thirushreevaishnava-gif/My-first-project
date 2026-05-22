

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json
import os
from datetime import datetime
import math
import csv

# -------- CONFIG --------
DATA_FILE = "parking_data.json"

# default number of slots per vehicle type (change these to fit your project)
DEFAULT_SLOTS = {
    "Car": 4,
    "Bike":3
}

# billing rates per hour (you can change for your mini project)
RATES = {
    "Car": 20,   # Rs 20 per hour for cars
    "Bike": 10   # Rs 10 per hour for bikes
}
# ------------------------

class ParkingSystem:
    def __init__(self, root):
        self.root = root
        root.title("Parking Slot Allotment - Mini Project")
        self.root.geometry("820x520")

        self.load_or_initialize()
        self.build_ui()
        self.refresh_treeview()

    # ---------------- data handling ----------------
    def load_or_initialize(self):
        """Load data from JSON if present else create initial slots."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    data = json.load(f)
                self.slots = data.get("slots", [])
            except Exception as e:
                messagebox.showwarning("Load error", f"Couldn't load {DATA_FILE}. Reinitializing.\n{e}")
                self.init_slots()
        else:
            self.init_slots()

    def init_slots(self):
        """Create initial slot list from DEFAULT_SLOTS."""
        self.slots = []
        idx = 1
        for vtype, count in DEFAULT_SLOTS.items():
            for _ in range(count):
                slot = {
                    "id": idx,
                    "type": vtype,
                    "status": "free",       # "free" or "occupied"
                    "vehicle_no": "",
                    "owner": "",
                    "entry_time": ""        # ISO format string when occupied
                }
                self.slots.append(slot)
                idx += 1
        self.save_data()

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump({"slots": self.slots}, f, indent=2)

    # ---------------- UI ----------------
    def build_ui(self):
        frm_top = ttk.Frame(self.root, padding=8)
        frm_top.pack(fill="x")

        ttk.Label(frm_top, text="Vehicle No:").grid(row=0, column=0, sticky="w")
        self.entry_vehicle = ttk.Entry(frm_top, width=16)
        self.entry_vehicle.grid(row=0, column=1, padx=6)

        ttk.Label(frm_top, text="Owner:").grid(row=0, column=2, sticky="w")
        self.entry_owner = ttk.Entry(frm_top, width=18)
        self.entry_owner.grid(row=0, column=3, padx=6)

        ttk.Label(frm_top, text="Type:").grid(row=0, column=4, sticky="w")
        self.combo_type = ttk.Combobox(frm_top, values=list(DEFAULT_SLOTS.keys()), state="readonly", width=10)
        self.combo_type.grid(row=0, column=5, padx=6)
        self.combo_type.current(0)

        btn_park = ttk.Button(frm_top, text="Park Vehicle", command=self.park_vehicle)
        btn_park.grid(row=0, column=6, padx=6)

        # second row controls: search / leave / reset / export
        frm_controls = ttk.Frame(self.root, padding=6)
        frm_controls.pack(fill="x")

        ttk.Label(frm_controls, text="Search Vehicle No:").pack(side="left")
        self.entry_search = ttk.Entry(frm_controls, width=14)
        self.entry_search.pack(side="left", padx=6)
        ttk.Button(frm_controls, text="Find", command=self.find_vehicle).pack(side="left", padx=4)
        ttk.Button(frm_controls, text="Leave (by vehicle)", command=self.leave_by_vehicle).pack(side="left", padx=6)
        ttk.Button(frm_controls, text="Leave (selected)", command=self.leave_selected).pack(side="left", padx=6)
        ttk.Button(frm_controls, text="Export CSV", command=self.export_csv).pack(side="left", padx=6)
        ttk.Button(frm_controls, text="Reset Parking", command=self.reset_parking).pack(side="left", padx=6)

        # Treeview to show slots
        cols = ("Slot ID", "Type", "Status", "Vehicle No", "Owner", "Entry Time")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=110 if c != "Entry Time" else 160, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<Double-1>", lambda e: self.leave_selected())

        # small help label
        ttk.Label(self.root, text="Double-click a row or use 'Leave (selected)' to free a slot. Data saved to parking_data.json.", foreground="gray").pack(anchor="w", padx=8, pady=(0,8))

    # ---------------- actions ----------------
    def refresh_treeview(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for s in self.slots:
            entry_display = ""
            if s["entry_time"]:
                try:
                    entry_display = datetime.fromisoformat(s["entry_time"]).strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    entry_display = s["entry_time"]
            self.tree.insert("", "end", values=(s["id"], s["type"], s["status"], s["vehicle_no"], s["owner"], entry_display))
        self.save_data()

    def park_vehicle(self):
        vno = self.entry_vehicle.get().strip().upper()
        owner = self.entry_owner.get().strip()
        vtype = self.combo_type.get().strip()

        if not vno:
            messagebox.showwarning("Missing data", "Please enter vehicle number.")
            return

        # check if vehicle already parked
        for s in self.slots:
            if s["status"] == "occupied" and s["vehicle_no"].upper() == vno:
                messagebox.showinfo("Already parked", f"Vehicle {vno} is already parked in slot {s['id']}.")
                return

        # find first free slot of that type
        for s in self.slots:
            if s["type"] == vtype and s["status"] == "free":
                s["status"] = "occupied"
                s["vehicle_no"] = vno
                s["owner"] = owner
                s["entry_time"] = datetime.now().isoformat()
                self.refresh_treeview()
                messagebox.showinfo("Parked", f"Vehicle {vno} parked in slot {s['id']}.")
                self.entry_vehicle.delete(0, tk.END)
                self.entry_owner.delete(0, tk.END)
                return

        messagebox.showwarning("Full", f"No free slots available for type: {vtype}")

    def find_vehicle(self):
        vno = self.entry_search.get().strip().upper()
        if not vno:
            messagebox.showwarning("Missing", "Enter vehicle number in Search box or use 'Leave (by vehicle)'.")
            return
        for s in self.slots:
            if s["status"] == "occupied" and s["vehicle_no"].upper() == vno:
                entry = s["entry_time"]
                try:
                    entry = datetime.fromisoformat(entry).strftime("%Y-%m-%d %H:%M:%S")
                except:
                    pass
                messagebox.showinfo("Found", f"Vehicle {vno} is in slot {s['id']} ({s['type']}).\nEntry: {entry}")
                # select it in treeview
                for iid in self.tree.get_children():
                    vals = self.tree.item(iid, "values")
                    if int(vals[0]) == s["id"]:
                        self.tree.selection_set(iid)
                        self.tree.see(iid)
                return
        messagebox.showinfo("Not found", f"Vehicle {vno} not found in parking.")

    def leave_by_vehicle(self):
        vno = self.entry_search.get().strip().upper()
        if not vno:
            vno = simpledialog.askstring("Vehicle No", "Enter vehicle number to leave:").strip().upper() if simpledialog.askstring else ""
        if not vno:
            return
        for s in self.slots:
            if s["status"] == "occupied" and s["vehicle_no"].upper() == vno:
                self.process_leave(s)
                return
        messagebox.showinfo("Not found", f"Vehicle {vno} not found.")

    def leave_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a slot row to free (double-click or click row + 'Leave (selected)').")
            return
        vals = self.tree.item(sel[0], "values")
        slot_id = int(vals[0])
        slot = next((x for x in self.slots if x["id"] == slot_id), None)
        if not slot:
            messagebox.showerror("Error", "Selected slot not found.")
            return
        if slot["status"] == "free":
            messagebox.showinfo("Already free", f"Slot {slot_id} is already free.")
            return
        self.process_leave(slot)

    def process_leave(self, slot):
        """Calculate fee, confirm, then free the slot."""
        # compute parked duration
        try:
            entry = datetime.fromisoformat(slot["entry_time"])
        except Exception:
            messagebox.showerror("Error", "Invalid entry time data.")
            return
        now = datetime.now()
        seconds = (now - entry).total_seconds()
        hours = math.ceil(seconds / 3600) if seconds > 0 else 1
        rate = RATES.get(slot["type"], 20)
        fee = hours * rate

        confirm = messagebox.askyesno(
            "Confirm Leave",
            f"Vehicle: {slot['vehicle_no']}\nSlot: {slot['id']} ({slot['type']})\nParked: {hours} hour(s)\nFee: Rs {fee}\n\nConfirm leave and free slot?"
        )
        if confirm:
            slot["status"] = "free"
            slot["vehicle_no"] = ""
            slot["owner"] = ""
            slot["entry_time"] = ""
            self.refresh_treeview()
            messagebox.showinfo("Left", f"Slot {slot['id']} is now free. Collected Rs {fee}.")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")], title="Save CSV")
        if not path:
            return
        try:
            with open(path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Slot ID", "Type", "Status", "Vehicle No", "Owner", "Entry Time"])
                for s in self.slots:
                    writer.writerow([s["id"], s["type"], s["status"], s["vehicle_no"], s["owner"], s["entry_time"]])
            messagebox.showinfo("Exported", f"Data exported to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not export CSV: {e}")

    def reset_parking(self):
        if messagebox.askyesno("Reset Parking", "This will clear all parked vehicles and re-create the initial slots. Continue?"):
            self.init_slots()
            self.refresh_treeview()
            messagebox.showinfo("Reset", "Parking has been reset.")

# -------- run the app --------
if __name__ == "__main__":
    root = tk.Tk()
    app = ParkingSystem(root)
    root.mainloop()
