import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

file_path = 'C:/Users/Sarthak/test/ipl_ball_by_ball.csv'
df_ball_by_ball = pd.read_csv(file_path)

def show_basic_match_info():
    toss_winners = df_ball_by_ball[['match_id', 'toss_winner']].drop_duplicates()
    print("Toss Winners per Match:")
    print(toss_winners.to_string(index=False))

    match_summary = df_ball_by_ball[['match_id', 'match_type', 'player_of_match']].drop_duplicates(subset=['match_id'])
    print("\nMatch Summary:")
    print(match_summary.to_string(index=False))


def innings_summary():
    innings_data = {}

    # Step 1: Collect data
    for _, row in df_ball_by_ball.iterrows():
        key = (row['match_id'], row['innings'])

        if key not in innings_data:
            innings_data[key] = {
                'runs': 0,
                'wickets': 0,
                'max_over': 0,
                'max_ball': 0
            }

        innings_data[key]['runs'] += int(row.get('runs_total', 0) or 0)

        if pd.notna(row.get('wicket_player_out')):
            innings_data[key]['wickets'] += 1

        innings_data[key]['max_over'] = max(
            innings_data[key]['max_over'], int(row.get('over', 0))
        )
        innings_data[key]['max_ball'] = max(
            innings_data[key]['max_ball'], int(row.get('ball', 0))
        )

    # Step 2: Print summary
    print("Innings Summary:")
    print("{:<10} {:<8} {:>8} {:>10} {:>8} {:>10}".format(
        "match_id", "innings", "runs", "wickets", "overs", "run_rate"
    ))
    print("-" * 60)

    for (match_id, innings), data in sorted(innings_data.items()):
        total_overs_completed = data['max_over'] + 1
        run_rate = data['runs'] / total_overs_completed if total_overs_completed > 0 else 0

        print("{:<10} {:<8} {:>8} {:>10} {:>8} {:>10.2f}".format(
            match_id,
            innings,
            data['runs'],
            data['wickets'],
            total_overs_completed,
            run_rate
        ))




def extras_breakdown():
    extras_data = {}

    # Step 1: Count extras
    for _, row in df_ball_by_ball.iterrows():
        extras = int(row.get('runs_extras', 0) or 0)
        if extras <= 0:
            continue

        match_id = row['match_id']
        extras_type = row['extras_type']

        if match_id not in extras_data:
            extras_data[match_id] = {}

        if extras_type not in extras_data[match_id]:
            extras_data[match_id][extras_type] = 0

        extras_data[match_id][extras_type] += 1

    # Step 2: Collect all extras types
    all_extras_types = set()
    for match_dict in extras_data.values():
        all_extras_types.update(match_dict.keys())

    all_extras_types = sorted(all_extras_types)

    # Step 3: Print table
    print("Extras Breakdown per Match:")

    # Column widths
    match_col_width = 10
    extra_col_width = 10

    # Print header
    print("{:<{w}}".format("match_id", w=match_col_width), end="")
    for et in all_extras_types:
        print("{:>{w}}".format(et, w=extra_col_width), end="")
    print()

    print("-" * (match_col_width + extra_col_width * len(all_extras_types)))

    # Print rows
    for match_id in sorted(extras_data.keys()):
        print("{:<{w}}".format(match_id, w=match_col_width), end="")
        for et in all_extras_types:
            value = extras_data[match_id].get(et, 0)
            print("{:>{w}}".format(value, w=extra_col_width), end="")
        print()




def batting_statistics():
    batter_data = {}
    
    # Step 1: Collect batting data using simple loops
    for _, row in df_ball_by_ball.iterrows():
        batter = row['batter']

        if batter not in batter_data:
            batter_data[batter] = {
                'batter': batter,
                'total_runs': 0,
                'balls_faced': 0,
                'fours': 0,
                'sixes': 0
            }

        runs = int(row.get('runs_batter', 0) or 0)

        batter_data[batter]['total_runs'] += runs
        batter_data[batter]['balls_faced'] += 1

        if runs == 4:
            batter_data[batter]['fours'] += 1
        elif runs == 6:
            batter_data[batter]['sixes'] += 1

    # Step 2: Convert dictionary to DataFrame
    batting_summary = pd.DataFrame(list(batter_data.values()))

    # Step 3: Calculate strike rate
    batting_summary['strike_rate'] = (
        batting_summary['total_runs'] / batting_summary['balls_faced']
    ) * 100
    batting_summary['strike_rate'] = batting_summary['strike_rate'].round(2)

    # Step 4: Print summary
    NAME_W = 22
    NUM_W = 12
    print("Batting Statistics Summary")
    print("{:<{nw}} {:>{w}} {:>{w}} {:>{w}} {:>{w}} {:>{w}}".format(
        "Batter", "Runs", "Balls", "4s", "6s", "SR",
        nw=NAME_W, w=NUM_W
    ))
    print("-" * (NAME_W + NUM_W * 5))
    for _, row in batting_summary.iterrows():
        print("{:<{nw}} {:>{w}} {:>{w}} {:>{w}} {:>{w}} {:>{w}.2f}".format(
            row['batter'],
            row['total_runs'],
            row['balls_faced'],
            row['fours'],
            row['sixes'],
            row['strike_rate'],
            nw=NAME_W, w=NUM_W
        ))

    # ================== VISUALIZATIONS ==================

    # Top 10 batters by total runs
    top_10_runs = batting_summary.sort_values(
        by='total_runs', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_runs['batter'], top_10_runs['total_runs'])
    plt.xlabel('Batter')
    plt.ylabel('Total Runs')
    plt.title('Top 10 Batters by Total Runs')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Top 10 batters by strike rate (minimum 50 balls)
    filtered_batting = batting_summary[batting_summary['balls_faced'] >= 50]

    top_10_sr = filtered_batting.sort_values(
        by='strike_rate', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_sr['batter'], top_10_sr['strike_rate'])
    plt.xlabel('Batter')
    plt.ylabel('Strike Rate')
    plt.title('Top 10 Batters by Strike Rate (Min 50 Balls)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Top 10 batters by fours
    top_10_fours = batting_summary.sort_values(
        by='fours', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_fours['batter'], top_10_fours['fours'])
    plt.xlabel('Batter')
    plt.ylabel('Number of 4s')
    plt.title('Top 10 Batters by Number of 4s')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Top 10 batters by sixes
    top_10_sixes = batting_summary.sort_values(
        by='sixes', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_sixes['batter'], top_10_sixes['sixes'])
    plt.xlabel('Batter')
    plt.ylabel('Number of 6s')
    plt.title('Top 10 Batters by Number of 6s')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def bowling_statistics():
    bowler_data = {}

    # Step 1: Collect bowling data using loops
    for _, row in df_ball_by_ball.iterrows():
        bowler = row['bowler']

        if bowler not in bowler_data:
            bowler_data[bowler] = {
                'bowler': bowler,
                'runs_conceded': 0,
                'balls_bowled': 0,
                'wickets_taken': 0
            }

        runs = int(row.get('runs_total', 0) or 0)
        bowler_data[bowler]['runs_conceded'] += runs
        bowler_data[bowler]['balls_bowled'] += 1

        if pd.notna(row.get('wicket_player_out')):
            bowler_data[bowler]['wickets_taken'] += 1

    # Step 2: Convert dictionary to DataFrame
    bowling_summary = pd.DataFrame(list(bowler_data.values()))

    # Step 3: Calculate overs and economy rate
    bowling_summary['overs_bowled'] = bowling_summary['balls_bowled'] / 6
    bowling_summary['economy_rate'] = (
        bowling_summary['runs_conceded'] / bowling_summary['overs_bowled']
    )

    # Step 4: Print summary
    print("Bowling Statistics Summary")

    NAME_W = 22
    NUM_W = 12

    print("{:<{nw}} {:>{w}} {:>{w}} {:>{w}} {:>{w}} {:>{w}}".format(
        "Bowler", "Runs", "Balls", "Overs", "Wickets", "Economy",
        nw=NAME_W, w=NUM_W
    ))
    print("-" * (NAME_W + NUM_W * 5))

    for _, row in bowling_summary.iterrows():
        print("{:<{nw}} {:>{w}} {:>{w}} {:>{w}.2f} {:>{w}} {:>{w}.2f}".format(
            row['bowler'],
            row['runs_conceded'],
            row['balls_bowled'],
            row['overs_bowled'],
            row['wickets_taken'],
            row['economy_rate'],
            nw=NAME_W, w=NUM_W
        ))


    # ================== VISUALIZATIONS ==================

    # Top 10 bowlers by wickets taken
    top_10_wickets = bowling_summary.sort_values(
        by='wickets_taken', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_wickets['bowler'], top_10_wickets['wickets_taken'])
    plt.xlabel('Bowler')
    plt.ylabel('Total Wickets')
    plt.title('Top 10 Bowlers by Total Wickets')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Top 10 bowlers by economy rate (minimum 10 overs)
    filtered_bowling = bowling_summary[bowling_summary['overs_bowled'] >= 10]

    top_10_economy = filtered_bowling.sort_values(
        by='economy_rate'
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_economy['bowler'], top_10_economy['economy_rate'])
    plt.xlabel('Bowler')
    plt.ylabel('Economy Rate')
    plt.title('Top 10 Bowlers by Economy Rate (Min 10 Overs)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Top 10 bowlers by runs conceded
    top_10_runs = bowling_summary.sort_values(
        by='runs_conceded', ascending=False
    ).head(10)

    plt.figure(figsize=(12, 6))
    plt.bar(top_10_runs['bowler'], top_10_runs['runs_conceded'])
    plt.xlabel('Bowler')
    plt.ylabel('Total Runs Conceded')
    plt.title('Top 10 Bowlers by Total Runs Conceded')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def player_role_and_teams():
    player_info = {}

    # Step 1: Process batters
    for _, row in df_ball_by_ball.iterrows():
        batter = row['batter']
        team = row['batting_team']

        if batter not in player_info:
            player_info[batter] = {}
            player_info[batter]['player'] = batter
            player_info[batter]['teams'] = []
            player_info[batter]['roles'] = []

        if team not in player_info[batter]['teams']:
            player_info[batter]['teams'].append(team)

        if 'Batter' not in player_info[batter]['roles']:
            player_info[batter]['roles'].append('Batter')

    # Step 2: Process bowlers
    for _, row in df_ball_by_ball.iterrows():
        bowler = row['bowler']
        team = row['bowling_team']

        if bowler not in player_info:
            player_info[bowler] = {}
            player_info[bowler]['player'] = bowler
            player_info[bowler]['teams'] = []
            player_info[bowler]['roles'] = []

        if team not in player_info[bowler]['teams']:
            player_info[bowler]['teams'].append(team)

        if 'Bowler' not in player_info[bowler]['roles']:
            player_info[bowler]['roles'].append('Bowler')

    # Step 3: Convert to DataFrame
    summary_rows = []

    for player in player_info:
        info = player_info[player]

        row = {}
        row['player'] = info['player']
        row['teams'] = info['teams']
        row['roles'] = info['roles']

        summary_rows.append(row)

    summary_df = pd.DataFrame(summary_rows)

    # Step 4: Print result
    print("Unique Player Role and Teams Summary")

    NAME_W = 25
    TEAM_W = 30
    ROLE_W = 20

    print("{:<{nw}} {:<{tw}} {:<{rw}}".format(
        "Player", "Teams", "Roles",
        nw=NAME_W+5, tw=TEAM_W+5, rw=ROLE_W+5
    ))
    print("-" * (NAME_W + TEAM_W + ROLE_W))

    for _, row in summary_df.iterrows():
        teams_str = ", ".join(row['teams'])
        roles_str = ", ".join(row['roles'])

        print("{:<{nw}} {:<{tw}} {:<{rw}}".format(
            row['player'],
            teams_str,
            roles_str,
            nw=NAME_W, tw=TEAM_W, rw=ROLE_W
        ))

def short_team_name(team_name):
    words = team_name.split()
    short = ""
    for word in words:
        short += word[0].upper()
    return short


def player_performance_visualization():
    player_name = input("Enter the name of the player you want to analyze: ")

    player_data = df_ball_by_ball[
        (df_ball_by_ball['batter'] == player_name) |
        (df_ball_by_ball['bowler'] == player_name)
    ]

    is_batter = player_name in player_data['batter'].unique()
    is_bowler = player_name in player_data['bowler'].unique()

    if not (is_batter or is_bowler):
        print(f"Player '{player_name}' not found in the dataset.")
        return

    visualization_type = None
    if is_batter and is_bowler:
        visualization_type = input(
            f"The player '{player_name}' is both a batter and a bowler. "
            "Do you want to visualize batting or bowling statistics? "
            "Enter 'batting' or 'bowling': "
        ).lower()
    elif is_batter:
        visualization_type = 'batting'
    elif is_bowler:
        visualization_type = 'bowling'

    match_teams = {}

    for _, row in df_ball_by_ball.iterrows():
        match_id = row['match_id']
        team1 = row['batting_team']
        team2 = row['bowling_team']

        if match_id not in match_teams:
            if team1 != team2:
                team1_short = short_team_name(team1)
                team2_short = short_team_name(team2)
                match_teams[match_id] = team1_short + " vs " + team2_short

    # ---------------- BATTLING ----------------
    if visualization_type == 'batting':
        match_runs = {}

        for _, row in player_data.iterrows():
            if row['batter'] == player_name:
                match_id = row['match_id']
                runs = int(row.get('runs_batter', 0) or 0)

                if match_id not in match_runs:
                    match_runs[match_id] = 0

                match_runs[match_id] += runs

        match_ids = []
        total_runs = []

        for match_id in match_runs:
            match_label = match_teams.get(match_id, str(match_id))
            match_ids.append(match_label)
            total_runs.append(match_runs[match_id])

        plt.figure(figsize=(12, 6))
        plt.bar(match_ids, total_runs, color='blue')
        plt.xlabel('Match ID')
        plt.ylabel('Total Runs Scored')
        plt.title(f'Total Runs Scored by {player_name} per Match')

    # ---------------- BOWLING ----------------
    elif visualization_type == 'bowling':
        match_wickets = {}

        for _, row in player_data.iterrows():
            if row['bowler'] == player_name and pd.notna(row['wicket_player_out']):
                match_id = row['match_id']

                if match_id not in match_wickets:
                    match_wickets[match_id] = 0

                match_wickets[match_id] += 1

        match_ids = []
        wickets_taken = []

        for match_id in match_wickets:
            match_label = match_teams.get(match_id, str(match_id))
            match_ids.append(match_label)
            wickets_taken.append(match_wickets[match_id])

        plt.figure(figsize=(12, 6))
        plt.bar(match_ids, wickets_taken, color='green')
        plt.xlabel('Match ID')
        plt.ylabel('Wickets Taken')
        plt.title(f'Wickets Taken by {player_name} per Match')

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def main_menu():
    while True:
        print("\n--- Cricket Data Analysis Menu ---")
        print("1. Show Match Toss and Summary Information")
        print("2. Show Innings Summary")
        print("3. Show Extras Breakdown")
        print("4. Show Batting Statistics")
        print("5. Show Bowling Statistics")
        print("6. Show Unique Players with Roles and Teams")
        print("7. Visualize Player Performance (Batting/Bowling)")
        print("0. Exit")

        choice = input("Enter your choice (0-7): ")

        if choice == '1':
            show_basic_match_info()
        elif choice == '2':
            innings_summary()
        elif choice == '3':
            extras_breakdown()
        elif choice == '4':
            batting_statistics()
        elif choice == '5':
            bowling_statistics()
        elif choice == '6':
            player_role_and_teams()
        elif choice == '7':
            player_performance_visualization()
        elif choice == '0':
            print("Exiting the program.")
            break
        else:
            print("Invalid choice. Please enter a number from 0 to 7.")


# Run the menu-driven program
if __name__ == "__main__":
    main_menu()
