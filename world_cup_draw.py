import sys
import copy

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================

COLORS = {
    'Deep Blue': '\033[94m', 
    'Sky Blue':  '\033[96m', 
    'Green':     '\033[92m', 
    'Red':       '\033[91m', 
    'RESET':     '\033[0m'   
}

# Mapping of Pot Position to Group Position based on bracket layout
FIXED_POSITIONS = {
    'ADGJ': {1: 1, 3: 2, 2: 3, 4: 4},
    'BEHK': {1: 1, 4: 2, 3: 3, 2: 4},
    'CFIL': {1: 1, 2: 2, 4: 3, 3: 4}
}

# Path definitions for Seed protection (Top 4 seeds separation)
PATHS = {
    'Green':     {'half': 2, 'groups': ['A', 'C', 'L'], 'limit_top4': 1, 'color': COLORS['Green']},
    'Red':       {'half': 2, 'groups': ['B', 'J', 'K'], 'limit_top4': 1, 'color': COLORS['Red']},
    'Sky Blue':  {'half': 1, 'groups': ['D', 'G', 'H'], 'limit_top4': 1, 'color': COLORS['Sky Blue']},
    'Deep Blue': {'half': 1, 'groups': ['E', 'F', 'I'], 'limit_top4': 1, 'color': COLORS['Deep Blue']},
}

GROUP_PATH_MAP = {}
for p_name, data in PATHS.items():
    for g in data['groups']:
        GROUP_PATH_MAP[g] = {'name': p_name, 'half': data['half'], 'color': data['color']}

# Official Team Data
ALL_TEAMS = {
    1: [
        {"id": 101, "name": "Mexico", "conf": ["CONCACAF"], "seed": 0, "fixed": "A"},
        {"id": 102, "name": "Canada", "conf": ["CONCACAF"], "seed": 0, "fixed": "B"},
        {"id": 103, "name": "USA", "conf": ["CONCACAF"], "seed": 0, "fixed": "D"},
        {"id": 104, "name": "Spain", "conf": ["UEFA"], "seed": 1},
        {"id": 105, "name": "Argentina", "conf": ["CONMEBOL"], "seed": 2},
        {"id": 106, "name": "France", "conf": ["UEFA"], "seed": 3},
        {"id": 107, "name": "England", "conf": ["UEFA"], "seed": 4},
        {"id": 108, "name": "Brazil", "conf": ["CONMEBOL"], "seed": 9},
        {"id": 109, "name": "Portugal", "conf": ["UEFA"], "seed": 9},
        {"id": 110, "name": "Netherlands", "conf": ["UEFA"], "seed": 9},
        {"id": 111, "name": "Belgium", "conf": ["UEFA"], "seed": 9},
        {"id": 112, "name": "Germany", "conf": ["UEFA"], "seed": 9},
    ],
    2: [
        {"id": 201, "name": "Croatia", "conf": ["UEFA"]},
        {"id": 202, "name": "Morocco", "conf": ["CAF"]},
        {"id": 203, "name": "Colombia", "conf": ["CONMEBOL"]},
        {"id": 204, "name": "Uruguay", "conf": ["CONMEBOL"]},
        {"id": 205, "name": "Switzerland", "conf": ["UEFA"]},
        {"id": 206, "name": "Japan", "conf": ["AFC"]},
        {"id": 207, "name": "Senegal", "conf": ["CAF"]},
        {"id": 208, "name": "IR Iran", "conf": ["AFC"]},
        {"id": 209, "name": "Korea Republic", "conf": ["AFC"]},
        {"id": 210, "name": "Ecuador", "conf": ["CONMEBOL"]},
        {"id": 211, "name": "Austria", "conf": ["UEFA"]},
        {"id": 212, "name": "Australia", "conf": ["AFC"]},
    ],
    3: [
        {"id": 301, "name": "Norway", "conf": ["UEFA"]},
        {"id": 302, "name": "Panama", "conf": ["CONCACAF"]},
        {"id": 303, "name": "Egypt", "conf": ["CAF"]},
        {"id": 304, "name": "Algeria", "conf": ["CAF"]},
        {"id": 305, "name": "Scotland", "conf": ["UEFA"]},
        {"id": 306, "name": "Paraguay", "conf": ["CONMEBOL"]},
        {"id": 307, "name": "Tunisia", "conf": ["CAF"]},
        {"id": 308, "name": "Côte d'Ivoire", "conf": ["CAF"]},
        {"id": 309, "name": "Uzbekistan", "conf": ["AFC"]},
        {"id": 310, "name": "Qatar", "conf": ["AFC"]},
        {"id": 311, "name": "Saudi Arabia", "conf": ["AFC"]},
        {"id": 312, "name": "South Africa", "conf": ["CAF"]},
    ],
    4: [
        {"id": 401, "name": "Jordan", "conf": ["AFC"]},
        {"id": 402, "name": "Cabo Verde", "conf": ["CAF"]},
        {"id": 403, "name": "Ghana", "conf": ["CAF"]},
        {"id": 404, "name": "Curaçao", "conf": ["CONCACAF"]},
        {"id": 405, "name": "Haiti", "conf": ["CONCACAF"]},
        {"id": 406, "name": "New Zealand", "conf": ["OFC"]},
        {"id": 407, "name": "UEFA Play-off A", "conf": ["UEFA"]},
        {"id": 408, "name": "UEFA Play-off B", "conf": ["UEFA"]},
        {"id": 409, "name": "UEFA Play-off C", "conf": ["UEFA"]},
        {"id": 410, "name": "UEFA Play-off D", "conf": ["UEFA"]},
        {"id": 411, "name": "FIFA Play-off 1", "conf": ["OFC", "CONCACAF", "CAF"], "is_pi": True},
        {"id": 412, "name": "FIFA Play-off 2", "conf": ["CONMEBOL", "CONCACAF", "AFC"], "is_pi": True},
    ]
}

# ==========================================
# CORE LOGIC
# ==========================================

class WorldCupDraw:
    def __init__(self):
        # Initialize empty groups structure
        self.groups = {l: {'teams': [], 'confeds': [], 'has_top4': False} for l in "ABCDEFGHIJKL"}
        self.top4_status = {}

    def initialize_hosts(self):
        """
        Pre-fills the fixed host teams (MEX, CAN, USA) with a hidden placeholder.
        This ensures their slots (A1, B1, D1) are technically occupied and protected
        from other Pot 1 teams, while appearing empty in the UI until selected.
        """
        host_teams = ["Mexico", "Canada", "USA"]
        
        for pot_num in [1]:
            for team_data in ALL_TEAMS[pot_num]:
                if team_data['name'] in host_teams:
                    group_id = team_data['fixed']
                    pos = self.get_position_in_group(group_id, pot_num)
                    
                    # Use a prefix to identify placeholders
                    placeholder_name = f"RESERVED_{team_data['name']}" 
                    self.groups[group_id]['teams'].append((placeholder_name, pos))

    def get_position_in_group(self, group_id, pot_number):
        """Returns the visual position (1-4) in the group based on the bracket schema."""
        schema = {}
        if group_id in "ADGJ": schema = FIXED_POSITIONS['ADGJ']
        elif group_id in "BEHK": schema = FIXED_POSITIONS['BEHK']
        else: schema = FIXED_POSITIONS['CFIL']
        return schema.get(pot_number, 4)

    def display_status(self):
        """Prints the current state of all groups."""
        print("\n--- GROUP STATUS ---")
        for g in "ABCDEFGHIJKL":
            path_info = GROUP_PATH_MAP.get(g, {'color': COLORS['RESET']})
            color_code = path_info['color']
            reset_code = COLORS['RESET']
            
            slots = ["", "", "", ""]
            current_teams = self.groups[g]['teams']
            for name, pos in current_teams:
                # Do not display reserved placeholders
                if not name.startswith("RESERVED_"): 
                    slots[pos - 1] = name
            
            line_content = f"Group {g}: {', '.join(slots)}"
            print(f"{color_code}{line_content}{reset_code}")
        print("--------------------\n")

    # --- CONSTRAINT CHECKING ---

    def check_hard_constraints(self, team, group_id, pot_number, state_groups=None, state_top4=None):
        """Checks immediate constraints: Geography, Group Size, and Seeds."""
        if state_groups is None: state_groups = self.groups
        if state_top4 is None: state_top4 = self.top4_status

        g = state_groups[group_id]
        
        # 1. Group Size Sequence
        # If group has a RESERVED placeholder, len is 1. 
        # Non-hosts from Pot 1 cannot enter because 1 != 0.
        if len(g['teams']) != (pot_number - 1): return False
        if len(g['teams']) >= 4: return False 
        
        # 2. Geographic Constraints (Confederation Separation)
        uefa_in_group = sum(1 for c in g['confeds'] if c == 'UEFA')
        for conf in team['conf']:
            if conf == 'UEFA':
                if uefa_in_group >= 2: return False
            else:
                if conf in g['confeds']: return False
        
        # 3. Minimum European Requirement (Closing Door Logic)
        # Prevents a group from closing (4th team) without at least 1 European team.
        team_is_uefa = 'UEFA' in team['conf']
        future_size = len(g['teams']) + 1
        future_uefa_count = uefa_in_group + (1 if team_is_uefa else 0)
        
        if future_size == 4 and future_uefa_count == 0:
            return False

        # 4. Pot 1 Seed Protection (Paths & Halves)
        if pot_number == 1:
            if team.get('seed', 0) in [1, 2, 3, 4]:
                path_info = GROUP_PATH_MAP[group_id]
                path_name = path_info['name']
                half = path_info['half']
                rank = team['seed']

                # Path exclusivity for Top 4 seeds
                if g['has_top4']: return False 
                for other_g in PATHS[path_name]['groups']:
                    if state_groups[other_g]['has_top4']: return False

                # Half separation (1 vs 2, 3 vs 4)
                partner = 2 if rank == 1 else 1 if rank == 2 else 4 if rank == 3 else 3
                partner_half = state_top4.get(partner)
                if partner_half is not None and half == partner_half: return False 
            
            # Constraints for Seed 9 (Standard Pot 1 teams) relative to paths could be added here
            # but are generally handled by available slots.

        return True

    def check_pot1_feasibility_fast(self, temp_groups, remaining_teams, temp_top4):
        """Heuristic check to ensure Top 4 seeds can still be placed."""
        seeds_pending = [t for t in remaining_teams if t.get('seed', 0) in [1, 2, 3, 4]]
        if not seeds_pending: return True
        return self.solve_seeds_only(seeds_pending, temp_groups, temp_top4)

    def solve_seeds_only(self, seeds_queue, temp_groups, temp_top4):
        """Recursive solver for Seeds only."""
        if not seeds_queue: return True
        next_seed = seeds_queue[0]
        rest_seeds = seeds_queue[1:]
        for g_code in "ABCDEFGHIJKL":
            if len(temp_groups[g_code]['teams']) != 0: continue 
            if self.check_hard_constraints(next_seed, g_code, 1, temp_groups, temp_top4):
                temp_groups[g_code]['has_top4'] = True
                path_info = GROUP_PATH_MAP[g_code]
                temp_top4[next_seed['seed']] = path_info['half']
                if self.solve_seeds_only(rest_seeds, temp_groups, temp_top4):
                    return True
                temp_groups[g_code]['has_top4'] = False
                del temp_top4[next_seed['seed']]
        return False

    def check_global_feasibility(self, temp_groups, current_pot_leftovers, future_teams):
        """
        Lookahead function to prevent deadlocks.
        Ensures that current placement doesn't make future placements impossible.
        """
        total_pending = current_pot_leftovers + future_teams
        
        # 1. Invalid State Detection (No Zombie Groups)
        # A group cannot be full (4 teams) with 0 Europeans.
        for g_code in "ABCDEFGHIJKL":
            g = temp_groups[g_code]
            if len(g['teams']) == 4:
                uefa_count = sum(1 for c in g['confeds'] if c == 'UEFA')
                if uefa_count == 0: return False

        if not total_pending: return True

        # 2. UEFA Reservation Check
        # If the number of remaining UEFA teams equals the number of groups needing UEFA,
        # those groups are strictly reserved for UEFA teams.
        uefa_needed = sum(1 for t in total_pending if 'UEFA' in t['conf'])
        
        open_groups_zero_uefa = [g_code for g_code, g in temp_groups.items() 
                                 if len(g['teams']) < 4 and sum(1 for c in g['confeds'] if c == 'UEFA') == 0]
        
        uefa_reserved_groups = set()
        if uefa_needed == len(open_groups_zero_uefa):
            uefa_reserved_groups = set(open_groups_zero_uefa)
        
        # 3. Remaining Capacity Analysis
        # Ensure there are enough valid slots for each confederation.
        strict_confeds = ["CONMEBOL", "AFC", "CAF", "CONCACAF", "OFC"]
        for conf in strict_confeds:
            needed = sum(1 for t in total_pending if conf in t['conf'])
            if needed == 0: continue
            
            valid_slots = 0
            for g_code, g in temp_groups.items():
                if len(g['teams']) < 4 and conf not in g['confeds']:
                    # If group is reserved for UEFA and only has 1 slot left, it's not valid for this conf.
                    if g_code in uefa_reserved_groups and len(g['teams']) == 3:
                        continue
                    valid_slots += 1
            if valid_slots < needed: return False

        # 4. Play-offs Feasibility
        pi_teams = [t for t in total_pending if t.get('is_pi', False)]
        for pi in pi_teams:
            slots = 0
            for g_code, g in temp_groups.items():
                if len(g['teams']) < 4:
                    if g_code in uefa_reserved_groups and len(g['teams']) == 3:
                        continue
                    conflict = False
                    for c in pi['conf']:
                        if c in g['confeds']: conflict = True
                    if not conflict: slots += 1
            if slots == 0: return False

        # 5. UEFA Distribution Check
        if uefa_needed < len(open_groups_zero_uefa): return False

        total_uefa_capacity = 0
        for g in temp_groups.values():
            uefa_here = sum(1 for c in g['confeds'] if c == 'UEFA')
            total_uefa_capacity += (2 - uefa_here)
        if total_uefa_capacity < uefa_needed: return False

        return True

    def can_remaining_teams_fit(self, teams_queue, temp_groups, pot_number, all_future_teams):
        """Backtracking helper with optimization heuristic."""
        if not teams_queue:
            return self.check_global_feasibility(temp_groups, [], all_future_teams)

        # Optimization: Sort by constraint difficulty
        # Teams that are PIs or Non-UEFA are harder to place; process them first.
        queue_sorted = sorted(teams_queue, key=lambda t: (
            0 if t.get('is_pi') else 
            1 if "UEFA" not in t['conf'] else 
            2
        ))
        next_team = queue_sorted[0]
        rest_of_teams = queue_sorted[1:]

        for g_code in "ABCDEFGHIJKL":
            if len(temp_groups[g_code]['teams']) != (pot_number - 1): continue

            if self.check_hard_constraints(next_team, g_code, pot_number, temp_groups, self.top4_status):
                temp_groups[g_code]['teams'].append(next_team)
                temp_groups[g_code]['confeds'].extend(next_team['conf'])
                
                if self.can_remaining_teams_fit(rest_of_teams, temp_groups, pot_number, all_future_teams):
                    return True
                
                temp_groups[g_code]['teams'].pop()
                for _ in next_team['conf']: temp_groups[g_code]['confeds'].pop()

        return False

    def assign_team(self, team, pot_number, teams_remaining_in_pot, future_pots_teams):
        """
        Main function to find a valid group for a team.
        Returns group_id or None if no valid assignment is found.
        """
        for group_id in "ABCDEFGHIJKL":
            if not self.check_hard_constraints(team, group_id, pot_number):
                continue

            sim_groups = copy.deepcopy(self.groups)
            sim_groups[group_id]['teams'].append(team) 
            sim_groups[group_id]['confeds'].extend(team['conf'])
            sim_top4 = copy.deepcopy(self.top4_status)

            if team.get('seed', 0) in [1, 2, 3, 4]:
                sim_groups[group_id]['has_top4'] = True
                path_info = GROUP_PATH_MAP[group_id]
                sim_top4[team['seed']] = path_info['half']

            valid_move = False
            
            if pot_number == 1:
                # Fast heuristic for Pot 1
                if self.check_pot1_feasibility_fast(sim_groups, teams_remaining_in_pot, sim_top4):
                    if self.check_global_feasibility(sim_groups, teams_remaining_in_pot, future_pots_teams):
                        valid_move = True
            else:
                # Full backtracking logic for Pots 2-4
                if not teams_remaining_in_pot:
                    if self.check_global_feasibility(sim_groups, [], future_pots_teams):
                        valid_move = True
                else:
                    if self.can_remaining_teams_fit(teams_remaining_in_pot, sim_groups, pot_number, future_pots_teams):
                        valid_move = True

            if valid_move:
                return group_id

        return None

    def execute_assignment(self, team, group_id, pot_num):
        """Commits the assignment to the system state."""
        pos = self.get_position_in_group(group_id, pot_num)
        self.groups[group_id]['teams'].append((team['name'], pos))
        self.groups[group_id]['confeds'].extend(team['conf'])
        
        if team.get('seed', 0) in [1, 2, 3, 4]:
            self.groups[group_id]['has_top4'] = True
            path_info = GROUP_PATH_MAP[group_id]
            self.top4_status[team['seed']] = path_info['half']
        return pos

def print_draw_history(history):
    print("\n📜 --- DRAW SEQUENCE ---")
    print(f"{'SEQ':<4} | {'POT':<3} | {'GROUP':<5} | {'TEAM NAME'}")
    print("-" * 50)
    for idx, record in enumerate(history, 1):
        print(f"{idx:<4} | {record['pot']:<3} | {record['group']:<5} | {record['team']}")
    print("-" * 50)

# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    system = WorldCupDraw()
    draw_history = [] 

    # 1. Initialize Hosts (Silent Protection)
    system.initialize_hosts()
    
    print("\n⚽ --- FIFA WORLD CUP 2026 DRAW SIMULATOR --- ⚽")
    print("Color Path Key:")
    print(f"  {COLORS['Deep Blue']}Deep Blue (E, F, I){COLORS['RESET']}")
    print(f"  {COLORS['Sky Blue']}Sky Blue (D, G, H){COLORS['RESET']}")
    print(f"  {COLORS['Green']}Green (A, C, L){COLORS['RESET']}")
    print(f"  {COLORS['Red']}Red (B, J, K){COLORS['RESET']}")

    for pot_num in [1, 2, 3, 4]:
        teams_in_pot = ALL_TEAMS[pot_num]
        print(f"\n================ POT {pot_num} ================")
        
        current_pot = list(teams_in_pot)
            
        while len(current_pot) > 0:
            print(f"\n---> Remaining in pot: {len(current_pot)}")
            for t in current_pot:
                label = "[HOST]" if t.get('fixed') else ""
                print(f"  {t['id']}: {t['name']} ({'/'.join(t['conf'])}) {label}")
            
            try:
                selection = input("\n>> Enter Drawn Team ID: ")
                team_id = int(selection)
                team = next((t for t in current_pot if t['id'] == team_id), None)
                
                if not team: print("❌ Invalid ID."); continue
                
                final_group = None
                is_host_confirmation = False

                if team.get('fixed'):
                    # --- HOST CONFIRMATION ---
                    final_group = team['fixed']
                    is_host_confirmation = True
                    
                    # Remove placeholder and insert official data
                    g = system.groups[final_group]
                    g['teams'] = [(t_name, pos) for t_name, pos in g['teams'] if not t_name.startswith("RESERVED_")]
                    
                    pos_num = system.get_position_in_group(final_group, pot_num)
                    g['teams'].append((team['name'], pos_num))
                    g['confeds'].extend(team['conf'])
                    
                else:
                    # --- STANDARD ASSIGNMENT ---
                    teams_remaining = [t for t in current_pot if t['id'] != team['id']]
                    future_teams = []
                    for p in range(pot_num + 1, 5): future_teams.extend(ALL_TEAMS[p])
                    
                    final_group = system.assign_team(team, pot_num, teams_remaining, future_teams)

                
                if final_group:
                    if not is_host_confirmation:
                        pos_num = system.execute_assignment(team, final_group, pot_num)
                    else:
                        pos_num = 1 # Hosts are always pos 1
                    
                    label_pos = f"{final_group}{pos_num}"
                    draw_history.append({"pot": pot_num, "team": team['name'], "group": final_group})
                    
                    print(f"\n✅ ASSIGNED: {team['name']} -> {label_pos}")
                    system.display_status()
                    current_pot = [t for t in current_pot if t['id'] != team_id]
                        
                else:
                    print(f"\n⛔ DEADLOCK DETECTED. The algorithm could not find a valid slot.")
                    print_draw_history(draw_history)
                    return

            except ValueError:
                print("❌ Please enter a number.")
    
    print("\n\n🎉 DRAW COMPLETED! 🎉")
    print_draw_history(draw_history)

if __name__ == "__main__":
    main()