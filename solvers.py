import numpy as np
import pulp
from scipy.optimize import linear_sum_assignment, linprog

class SimplexSolver:
    def solve(self, objective_coeffs, constraints, rhs, constraint_types, maximize=True):
        """
        Solves the Linear Programming problem using PuLP.
        
        Args:
            objective_coeffs: List of coefficients for the objective function.
            constraints: List of lists, where each inner list represents coefficients for a constraint.
            rhs: List of Right-Hand Side values for constraints.
            constraint_types: List of strings ('<=', '>=', '=') for each constraint.
            maximize: Boolean, True for maximization, False for minimization.
            
        Returns:
            Dictionary containing status, objective value, variables, and sensitivity analysis.
        """
        # Define the problem
        prob = pulp.LpProblem("Simplex_Problem", pulp.LpMaximize if maximize else pulp.LpMinimize)
        
        # Define variables
        num_vars = len(objective_coeffs)
        vars = [pulp.LpVariable(f"X_{i+1}", lowBound=0) for i in range(num_vars)]
        
        # Objective Function
        prob += pulp.lpSum([objective_coeffs[i] * vars[i] for i in range(num_vars)])
        
        # Constraints
        for i in range(len(constraints)):
            if constraint_types[i] == '<=':
                prob += pulp.lpSum([constraints[i][j] * vars[j] for j in range(num_vars)]) <= rhs[i], f"Constraint_{i+1}"
            elif constraint_types[i] == '>=':
                prob += pulp.lpSum([constraints[i][j] * vars[j] for j in range(num_vars)]) >= rhs[i], f"Constraint_{i+1}"
            else:
                prob += pulp.lpSum([constraints[i][j] * vars[j] for j in range(num_vars)]) == rhs[i], f"Constraint_{i+1}"
                
        # Solve
        prob.solve()
        
        # Results
        result = {
            "status": pulp.LpStatus[prob.status],
            "objective_value": pulp.value(prob.objective),
            "variables": {v.name: v.varValue for v in prob.variables()},
            "shadow_prices": {},
            "slack": {}
        }
        
        # Sensitivity Analysis (Shadow Prices)
        for name, c in prob.constraints.items():
            result["shadow_prices"][name] = c.pi
            result["slack"][name] = c.slack
            
        return result

class AssignmentSolver:
    def solve(self, cost_matrix):
        """
        Solves the Assignment Problem using the Hungarian Algorithm (scipy).
        
        Args:
            cost_matrix: 2D list or numpy array representing costs.
            
        Returns:
            Dictionary containing total cost and assignments.
        """
        cost_matrix = np.array(cost_matrix)
        row_ind, col_ind = linear_sum_assignment(cost_matrix)
        
        total_cost = cost_matrix[row_ind, col_ind].sum()
        assignments = list(zip(row_ind, col_ind))
        
        return {
            "total_cost": total_cost,
            "assignments": assignments
        }

class TransportationSolver:
    def solve_vam(self, cost_matrix, supply, demand):
        """
        Finds an initial feasible solution using Vogel's Approximation Method (VAM).
        Note: This is a simplified implementation for demonstration.
        """
        cost_matrix = np.array(cost_matrix, dtype=float)
        supply = np.array(supply, dtype=float)
        demand = np.array(demand, dtype=float)
        
        rows, cols = cost_matrix.shape
        allocation = np.zeros((rows, cols))
        
        # Working copies
        s = supply.copy()
        d = demand.copy()
        costs = cost_matrix.copy()
        
        # Mask for exhausted rows/cols
        row_done = [False] * rows
        col_done = [False] * cols
        
        while np.sum(s) > 0 and np.sum(d) > 0:
            # Calculate penalties
            row_penalties = []
            for i in range(rows):
                if not row_done[i]:
                    row = costs[i, :]
                    valid_costs = [c for j, c in enumerate(row) if not col_done[j]]
                    if len(valid_costs) >= 2:
                        sorted_costs = sorted(valid_costs)
                        row_penalties.append((sorted_costs[1] - sorted_costs[0], i, 'row'))
                    elif len(valid_costs) == 1:
                        row_penalties.append((valid_costs[0], i, 'row'))
                    else:
                        row_penalties.append((-1, i, 'row')) # Should not happen if logic is correct
            
            col_penalties = []
            for j in range(cols):
                if not col_done[j]:
                    col = costs[:, j]
                    valid_costs = [c for i, c in enumerate(col) if not row_done[i]]
                    if len(valid_costs) >= 2:
                        sorted_costs = sorted(valid_costs)
                        col_penalties.append((sorted_costs[1] - sorted_costs[0], j, 'col'))
                    elif len(valid_costs) == 1:
                        col_penalties.append((valid_costs[0], j, 'col'))
                    else:
                        col_penalties.append((-1, j, 'col'))

            # Find max penalty
            all_penalties = row_penalties + col_penalties
            if not all_penalties:
                break
                
            all_penalties.sort(key=lambda x: x[0], reverse=True)
            max_penalty = all_penalties[0]
            
            # Allocate
            if max_penalty[2] == 'row':
                r_idx = max_penalty[1]
                # Find min cost in this row
                c_idx = -1
                min_c = float('inf')
                for j in range(cols):
                    if not col_done[j]:
                        if costs[r_idx, j] < min_c:
                            min_c = costs[r_idx, j]
                            c_idx = j
            else:
                c_idx = max_penalty[1]
                # Find min cost in this col
                r_idx = -1
                min_c = float('inf')
                for i in range(rows):
                    if not row_done[i]:
                        if costs[i, c_idx] < min_c:
                            min_c = costs[i, c_idx]
                            r_idx = i
            
            qty = min(s[r_idx], d[c_idx])
            allocation[r_idx, c_idx] = qty
            s[r_idx] -= qty
            d[c_idx] -= qty
            
            if s[r_idx] == 0:
                row_done[r_idx] = True
            if d[c_idx] == 0:
                col_done[c_idx] = True
                
        total_cost = np.sum(allocation * cost_matrix)
        return {
            "method": "Vogel's Approximation Method",
            "total_cost": total_cost,
            "allocation": allocation.tolist()
        }

    def solve_optimal(self, cost_matrix, supply, demand):
        """
        Solves the Transportation Problem optimally using Linear Programming (MODI equivalent).
        """
        cost_matrix = np.array(cost_matrix)
        supply = np.array(supply)
        demand = np.array(demand)
        rows, cols = cost_matrix.shape
        
        # Flatten for linprog
        c = cost_matrix.flatten()
        
        # Equality constraints for supply (rows)
        A_eq = []
        b_eq = []
        
        for i in range(rows):
            row_constraint = np.zeros(rows * cols)
            row_constraint[i*cols : (i+1)*cols] = 1
            A_eq.append(row_constraint)
            b_eq.append(supply[i])
            
        # Equality constraints for demand (cols)
        for j in range(cols):
            col_constraint = np.zeros(rows * cols)
            for i in range(rows):
                col_constraint[i*cols + j] = 1
            A_eq.append(col_constraint)
            b_eq.append(demand[j])
            
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method='highs')
        
        if res.success:
            allocation = res.x.reshape(rows, cols)
            return {
                "method": "Optimal (MODI/Simplex)",
                "total_cost": res.fun,
                "allocation": allocation.tolist()
            }
        else:
            return {"error": "Optimization failed"}
