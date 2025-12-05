import customtkinter as ctk
import numpy as np
from solvers import SimplexSolver, AssignmentSolver, TransportationSolver

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# --- DATASETS ---

SIMPLEX_DATA = {
    "products": [
        "Biryani Kit", "Karahi Kit", "Daal Chawal", "Pasta Kit", "Zinger Kit",
        "Fruit Basket", "Desi Salad", "Smoothie Mix", "Stir Fry", "Soup Mix"
    ],
    "profits": [350, 300, 120, 450, 250, 200, 100, 180, 150, 140],
    "resources": [
        "Prep Labor (hrs)", "Assembly Labor (hrs)", "Cold Storage (ft3)", "Raw Material (kg)",
        "Max Demand Biryani", "Max Demand Karahi", "Max Demand Pasta", "Max Demand Burger",
        "Max Limit Fruit", "Max Limit Salad"
    ],
    "matrix": [
        [0.25, 0.20, 0.10, 0.15, 0.12, 0.00, 0.00, 0.00, 0.00, 0.00], # Prep
        [0.05, 0.05, 0.05, 0.05, 0.08, 0.10, 0.08, 0.12, 0.10, 0.10], # Assembly
        [0.8, 0.6, 0.4, 0.5, 0.5, 0.3, 0.2, 0.2, 0.3, 0.2],           # Storage
        [0.5, 0.4, 0.2, 0.3, 0.25, 0.00, 0.00, 0.00, 0.00, 0.00],     # Raw Mat
        [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],           # Max Biryani
        [0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],           # Max Karahi
        [0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],           # Max Pasta
        [0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],           # Max Burger
        [0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],           # Max Fruit
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0]            # Max Salad
    ],
    "rhs": [120, 160, 500, 1000, 300, 300, 200, 250, 150, 150]
}

ASSIGNMENT_DATA = {
    "drivers": ["Ali", "Bilal", "Danish", "Fahad", "Hamza", "Imran", "Kashif", "Noman", "Rizwan", "Yasir"],
    "zones": ["Gulberg", "DHA Ph5", "Johar Tn", "Wapda Tn", "Model Tn", "Cantt", "Garden Tn", "Township", "Valencia", "Bahria Tn"],
    "costs": [
        [20, 35, 45, 60, 25, 30, 20, 50, 65, 90],
        [35, 25, 50, 65, 40, 20, 35, 55, 70, 85],
        [50, 55, 20, 30, 40, 45, 35, 25, 35, 60],
        [65, 70, 35, 25, 55, 60, 50, 40, 20, 50],
        [30, 40, 35, 50, 15, 35, 25, 40, 55, 80],
        [35, 25, 55, 70, 40, 20, 45, 60, 75, 90],
        [25, 40, 30, 45, 20, 40, 15, 35, 50, 75],
        [55, 60, 25, 40, 45, 50, 35, 20, 30, 55],
        [70, 75, 40, 25, 60, 65, 50, 35, 20, 45],
        [85, 80, 55, 45, 75, 80, 70, 50, 40, 25]
    ]
}

TRANSPORTATION_DATA = {
    "supply": [50, 60, 40, 70, 50, 40, 60, 50, 30, 50],
    "demand": [60, 70, 50, 40, 50, 40, 30, 60, 40, 60],
    "costs": [
        [1500, 2500, 1200, 1800, 2200, 1400, 1600, 2800, 2600, 2400], # Multan Rd
        [2800, 3000, 2000, 2500, 2800, 1800, 1500, 800, 600, 1000],   # Raiwind Rd
        [1800, 1500, 1600, 1200, 1400, 1000, 1800, 2200, 2000, 2200], # Ferozepur Rd
        [2500, 2200, 2800, 2400, 2000, 2600, 3000, 3500, 3200, 3400], # GT Road
        [2200, 2400, 2600, 2800, 2500, 2400, 2800, 3200, 3000, 3200], # Sheikhupura Rd
        [1200, 1800, 1500, 1600, 1800, 1400, 1600, 2500, 2400, 2200], # Bund Road
        [2000, 1800, 2200, 2000, 1600, 2200, 2500, 3000, 2800, 3000], # Ring Road N
        [1600, 1200, 1400, 1500, 1000, 1600, 1800, 2000, 1800, 2000], # Ring Road S
        [800, 2000, 600, 1200, 1800, 1000, 1200, 2200, 2000, 1800],   # Thokar
        [3000, 2800, 3200, 2600, 2400, 3000, 3400, 3800, 3600, 3800]  # Shahdara
    ]
}

class SimplexFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.solver = SimplexSolver()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0) # Fixed height for inputs
        self.grid_rowconfigure(2, weight=1) # Allow results to expand
        
        # Controls
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_generate = ctk.CTkButton(self.control_frame, text="Load Case Study (Pakistan Market)", command=self.load_case_study)
        self.btn_generate.pack(side="left", padx=5)
        
        self.btn_solve = ctk.CTkButton(self.control_frame, text="Solve Simplex", command=self.solve)
        self.btn_solve.pack(side="left", padx=5)
        
        # Inputs
        self.input_scroll = ctk.CTkScrollableFrame(self, label_text="Production Optimization Model", height=250)
        self.input_scroll.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        # Description
        desc = ("Context: Cloud Kitchen in Lahore producing 'Ready-to-Cook' kits and 'Fresh Bundles'.\n"
                "Objective: Maximize Profit (PKR).\n"
                "Constraints: Prep Labor, Assembly Labor, Cold Storage, Raw Materials.")
        ctk.CTkLabel(self.input_scroll, text=desc, justify="left", text_color="gray").grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.obj_entries = []
        self.constraint_rows = []
        
        self.setup_inputs()
        
        # Results
        self.result_text = ctk.CTkTextbox(self)
        self.result_text.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        
    def setup_inputs(self):
        # Objective Function
        lbl = ctk.CTkLabel(self.input_scroll, text="Objective Function (Profit per Unit in PKR):")
        lbl.grid(row=1, column=0, sticky="w", pady=5)
        
        obj_frame = ctk.CTkFrame(self.input_scroll)
        obj_frame.grid(row=2, column=0, sticky="ew", pady=5)
        
        # Create a grid for inputs to make them readable
        for i in range(10):
            f = ctk.CTkFrame(obj_frame, fg_color="transparent")
            f.pack(side="left", padx=2)
            
            lbl_name = ctk.CTkLabel(f, text=SIMPLEX_DATA["products"][i], font=("Arial", 10))
            lbl_name.pack()
            
            ent = ctk.CTkEntry(f, width=60, placeholder_text=f"X{i+1}")
            ent.pack()
            self.obj_entries.append(ent)
            
        # Constraints
        lbl = ctk.CTkLabel(self.input_scroll, text="Constraints (Resource Consumption):")
        lbl.grid(row=3, column=0, sticky="w", pady=5)
        
        for i in range(10): # Keep 10 rows available, but we will label the first 4
            row_frame = ctk.CTkFrame(self.input_scroll)
            row_frame.grid(row=4+i, column=0, sticky="ew", pady=2)
            
            # Label for the constraint
            c_name = f"C{i+1}"
            if i < len(SIMPLEX_DATA["resources"]):
                c_name = SIMPLEX_DATA["resources"][i]
            
            ctk.CTkLabel(row_frame, text=c_name, width=120, anchor="w").pack(side="left", padx=5)
            
            row_entries = []
            for j in range(10):
                ent = ctk.CTkEntry(row_frame, width=60, placeholder_text="0")
                ent.pack(side="left", padx=2)
                row_entries.append(ent)
            
            lbl_leq = ctk.CTkLabel(row_frame, text="<=")
            lbl_leq.pack(side="left", padx=5)
            
            rhs = ctk.CTkEntry(row_frame, width=80, placeholder_text="Limit")
            rhs.pack(side="left", padx=2)
            
            self.constraint_rows.append((row_entries, rhs))

    def load_case_study(self):
        # Objective Coeffs
        for i, ent in enumerate(self.obj_entries):
            ent.delete(0, "end")
            ent.insert(0, str(SIMPLEX_DATA["profits"][i]))
            
        # Constraints
        # Clear all first
        for row_entries, rhs in self.constraint_rows:
            for ent in row_entries:
                ent.delete(0, "end")
                ent.insert(0, "0")
            rhs.delete(0, "end")
            rhs.insert(0, "0")

        # Fill specific data
        for i, row_data in enumerate(SIMPLEX_DATA["matrix"]):
            row_entries, rhs = self.constraint_rows[i]
            for j, val in enumerate(row_data):
                row_entries[j].delete(0, "end")
                row_entries[j].insert(0, str(val))
            
            rhs.delete(0, "end")
            rhs.insert(0, str(SIMPLEX_DATA["rhs"][i]))

    def solve(self):
        try:
            obj = [float(e.get() or 0) for e in self.obj_entries]
            constraints = []
            rhs = []
            types = []
            
            for row_entries, rhs_ent in self.constraint_rows:
                # Only include rows that have a non-zero RHS or non-zero coefficients to avoid cluttering solver
                # But for simplicity, we can include all, 0 <= 0 is valid.
                # However, let's check if the row is "active" (has any input)
                row_vals = [float(e.get() or 0) for e in row_entries]
                rhs_val = float(rhs_ent.get() or 0)
                
                if any(row_vals) or rhs_val > 0:
                    constraints.append(row_vals)
                    rhs.append(rhs_val)
                    types.append('<=')
                
            result = self.solver.solve(obj, constraints, rhs, types, maximize=True)
            
            txt = f"Status: {result['status']}\n"
            txt += f"Max Profit: PKR {result['objective_value']:,.2f}\n\n"
            txt += "Optimal Production Mix:\n"
            
            # Map variables back to names
            for i, name in enumerate(SIMPLEX_DATA["products"]):
                var_name = f"X_{i+1}"
                val = result['variables'].get(var_name, 0.0)
                if val > 0:
                    txt += f"  {name} ({var_name}): {val} units\n"
                
            txt += "\nSensitivity Analysis (Shadow Prices):\n"
            txt += "Value of one extra unit of resource:\n"
            for k, v in result['shadow_prices'].items():
                # Try to map constraint name back to resource name
                c_idx = int(k.split('_')[1]) - 1
                c_name = k
                if c_idx < len(SIMPLEX_DATA["resources"]):
                     c_name = SIMPLEX_DATA["resources"][c_idx]
                
                if v != 0:
                    txt += f"  {c_name}: PKR {v:.2f}\n"
                
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", txt)
            
        except Exception as e:
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", f"Error: {str(e)}")


class AssignmentFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.solver = AssignmentSolver()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0) # Fixed height for inputs
        self.grid_rowconfigure(2, weight=1) # Allow results to expand
        
        # Controls
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_generate = ctk.CTkButton(self.control_frame, text="Load Case Study (Lahore Delivery)", command=self.load_case_study)
        self.btn_generate.pack(side="left", padx=5)
        
        self.btn_solve = ctk.CTkButton(self.control_frame, text="Solve Assignment", command=self.solve)
        self.btn_solve.pack(side="left", padx=5)
        
        # Matrix Input
        self.input_scroll = ctk.CTkScrollableFrame(self, label_text="Delivery Logistics Model", height=250)
        self.input_scroll.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        # Description
        desc = ("Context: Assigning 10 Riders to 10 Delivery Zones in Lahore.\n"
                "Objective: Minimize Total Time (Minutes).\n"
                "Rows: Drivers (Ali, Bilal...). Columns: Zones (Gulberg, DHA...).")
        ctk.CTkLabel(self.input_scroll, text=desc, justify="left", text_color="gray").pack(anchor="w", padx=5, pady=5)
        
        # Headers
        header_frame = ctk.CTkFrame(self.input_scroll)
        header_frame.pack(pady=2)
        ctk.CTkLabel(header_frame, text="Driver\\Zone", width=80).pack(side="left")
        for z in ASSIGNMENT_DATA["zones"]:
            # Truncate for display
            ctk.CTkLabel(header_frame, text=z[:6], width=50).pack(side="left", padx=1)

        self.matrix_entries = []
        for i in range(10):
            row_entries = []
            row_frame = ctk.CTkFrame(self.input_scroll)
            row_frame.pack(pady=2)
            
            d_name = ASSIGNMENT_DATA["drivers"][i]
            ctk.CTkLabel(row_frame, text=d_name, width=80, anchor="w").pack(side="left")
            
            for j in range(10):
                ent = ctk.CTkEntry(row_frame, width=50)
                ent.pack(side="left", padx=1)
                row_entries.append(ent)
            self.matrix_entries.append(row_entries)
            
        # Results
        self.result_text = ctk.CTkTextbox(self)
        self.result_text.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

    def load_case_study(self):
        for i, row in enumerate(self.matrix_entries):
            for j, ent in enumerate(row):
                ent.delete(0, "end")
                ent.insert(0, str(ASSIGNMENT_DATA["costs"][i][j]))

    def solve(self):
        try:
            matrix = []
            for row in self.matrix_entries:
                matrix.append([float(e.get() or 0) for e in row])
                
            result = self.solver.solve(matrix)
            
            txt = f"Total Min Time: {result['total_cost']} Minutes\n\nAssignments:\n"
            for r, c in result['assignments']:
                driver = ASSIGNMENT_DATA["drivers"][r]
                zone = ASSIGNMENT_DATA["zones"][c]
                cost = matrix[r][c]
                txt += f"  {driver} -> {zone} ({cost} min)\n"
                
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", txt)
        except Exception as e:
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", f"Error: {str(e)}")


class TransportationFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.solver = TransportationSolver()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0) # Fixed height for inputs
        self.grid_rowconfigure(2, weight=1) # Allow results to expand
        
        self.sources = ["Multan Rd", "Raiwind Rd", "Ferozepur", "GT Road", "Sheikhupura", "Bund Rd", "Ring Rd N", "Ring Rd S", "Thokar", "Shahdara"]
        self.destinations = ["Gulberg", "DHA", "Johar Tn", "Model Tn", "Cantt", "Township", "Wapda Tn", "Bahria Tn", "Lake City", "Valencia"]

        # Controls
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_generate = ctk.CTkButton(self.control_frame, text="Load Case Study (Lahore Logistics)", command=self.load_case_study)
        self.btn_generate.pack(side="left", padx=5)
        
        self.btn_solve = ctk.CTkButton(self.control_frame, text="Solve (VAM + Optimal)", command=self.solve)
        self.btn_solve.pack(side="left", padx=5)
        
        # Inputs
        self.input_scroll = ctk.CTkScrollableFrame(self, label_text="Inventory Distribution Model", height=250)
        self.input_scroll.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        # Description
        desc = ("Context: Shipping Stock from 10 Lahore Warehouses to 10 Retail Hubs.\n"
                "Objective: Minimize Shipping Cost (PKR).\n"
                "Units: Truckloads.")
        ctk.CTkLabel(self.input_scroll, text=desc, justify="left", text_color="gray").pack(anchor="w", padx=5, pady=5)
        
        # Headers
        header_frame = ctk.CTkFrame(self.input_scroll)
        header_frame.pack(pady=2)
        ctk.CTkLabel(header_frame, text="Src\\Dest", width=80).pack(side="left")
        for dest in self.destinations:
            ctk.CTkLabel(header_frame, text=dest[:6], width=50).pack(side="left", padx=1)
        ctk.CTkLabel(header_frame, text="Supply", width=60).pack(side="left", padx=5)
        
        self.matrix_entries = []
        self.supply_entries = []
        self.demand_entries = []
        
        # Matrix + Supply
        for i in range(10):
            row_frame = ctk.CTkFrame(self.input_scroll)
            row_frame.pack(pady=2)
            ctk.CTkLabel(row_frame, text=self.sources[i], width=80, anchor="w").pack(side="left")
            
            row_ents = []
            for j in range(10):
                ent = ctk.CTkEntry(row_frame, width=50)
                ent.pack(side="left", padx=1)
                row_ents.append(ent)
            self.matrix_entries.append(row_ents)
            
            sup = ctk.CTkEntry(row_frame, width=60)
            sup.pack(side="left", padx=5)
            self.supply_entries.append(sup)
            
        # Demand Row
        demand_frame = ctk.CTkFrame(self.input_scroll)
        demand_frame.pack(pady=5)
        ctk.CTkLabel(demand_frame, text="Demand", width=80).pack(side="left")
        for j in range(10):
            ent = ctk.CTkEntry(demand_frame, width=50)
            ent.pack(side="left", padx=1)
            self.demand_entries.append(ent)
            
        # Results
        self.result_text = ctk.CTkTextbox(self)
        self.result_text.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

    def load_case_study(self):
        # Costs
        for i, row in enumerate(self.matrix_entries):
            for j, ent in enumerate(row):
                ent.delete(0, "end")
                ent.insert(0, str(TRANSPORTATION_DATA["costs"][i][j]))
        
        # Supply
        for i, ent in enumerate(self.supply_entries):
            ent.delete(0, "end")
            ent.insert(0, str(TRANSPORTATION_DATA["supply"][i]))
            
        # Demand
        for i, ent in enumerate(self.demand_entries):
            ent.delete(0, "end")
            ent.insert(0, str(TRANSPORTATION_DATA["demand"][i]))

    def solve(self):
        try:
            matrix = []
            for row in self.matrix_entries:
                matrix.append([float(e.get() or 0) for e in row])
            
            supply = [float(e.get() or 0) for e in self.supply_entries]
            demand = [float(e.get() or 0) for e in self.demand_entries]
            
            if sum(supply) != sum(demand):
                self.result_text.delete("0.0", "end")
                self.result_text.insert("0.0", f"Error: Unbalanced problem! Supply ({sum(supply)}) != Demand ({sum(demand)})")
                return

            # VAM
            vam_res = self.solver.solve_vam(matrix, supply, demand)
            
            # Optimal
            opt_res = self.solver.solve_optimal(matrix, supply, demand)
            
            txt = "--- Initial Solution (VAM) ---\n"
            txt += f"Total Cost: PKR {vam_res['total_cost']:,.2f}\n"
            
            txt += "\n--- Optimal Solution (MODI/Simplex) ---\n"
            if "error" in opt_res:
                txt += f"Error: {opt_res['error']}\n"
            else:
                txt += f"Total Cost: PKR {opt_res['total_cost']:,.2f}\n"
                txt += "Non-zero Allocations (Truckloads):\n"
                alloc = np.array(opt_res['allocation'])
                rows, cols = alloc.shape
                for r in range(rows):
                    for c in range(cols):
                        if alloc[r, c] > 0:
                            src = self.sources[r]
                            dst = self.destinations[c]
                            txt += f"  {src} -> {dst}: {alloc[r, c]:.0f}\n"
            
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", txt)
            
        except Exception as e:
            self.result_text.delete("0.0", "end")
            self.result_text.insert("0.0", f"Error: {str(e)}")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Online Grocery Chain OR System")
        self.geometry("1100x800")
        
        # Navigation
        self.nav_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.nav_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.lbl_logo = ctk.CTkLabel(self.nav_frame, text="OR System", font=ctk.CTkFont(size=20, weight="bold"))
        self.lbl_logo.grid(row=0, column=0, padx=20, pady=20)
        
        self.btn_simplex = ctk.CTkButton(self.nav_frame, text="Simplex (LP)", command=lambda: self.show_frame("Simplex"))
        self.btn_simplex.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_assign = ctk.CTkButton(self.nav_frame, text="Assignment", command=lambda: self.show_frame("Assignment"))
        self.btn_assign.grid(row=2, column=0, padx=20, pady=10)
        
        self.btn_trans = ctk.CTkButton(self.nav_frame, text="Transportation", command=lambda: self.show_frame("Transportation"))
        self.btn_trans.grid(row=3, column=0, padx=20, pady=10)
        
        # Frames
        self.frames = {}
        self.frames["Simplex"] = SimplexFrame(self)
        self.frames["Assignment"] = AssignmentFrame(self)
        self.frames["Transportation"] = TransportationFrame(self)
        
        self.show_frame("Simplex")
        
    def show_frame(self, name):
        for frame in self.frames.values():
            frame.grid_forget()
        self.frames[name].grid(row=0, column=1, sticky="nsew")

if __name__ == "__main__":
    app = App()
    app.mainloop()
