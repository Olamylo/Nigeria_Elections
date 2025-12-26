import pandas as pd

# read teh csv file into a pandas DataFrame from teh folder
file = "C:/Nigerian Elections 2003-2023.csv"
df = pd.read_csv(file, skiprows= 1)

sheets = ['2003', '2011', '2015', '2019', '2023']

for sheet in sheets:
    print(f"\n\n{'='*80}\nANALYSIS FOR ELECTION YEAR: {sheet}\n{'='*80}\n")

    excel_file = "C:/Users/media/Downloads/26_12_25/Nigerian Elections 2003-2023 Final.xlsx"
    df = pd.read_excel(excel_file, sheet_name=f"{sheet}",engine= "openpyxl")

    print(df.head())

    df.columns = df.columns.str.strip()

    # Identify candidate ethnicity based on names/regions
    candidate_ethnicity = {
        'PDP-Obasanjo': 'Yoruba',
        'CPC-Buhari': 'Hausa-Fulani',
        'Ojukwu': 'Igbo',
        'PDP-Goodluck Jonathan': 'Minority',
        'CPC-Muhammadu Buhari': 'Hausa-Fulani',
        'ACN-Nuhu Ribadu': 'Hausa-Fulani',
        'ANPP-Ibrahim Shekarau': 'Hausa-Fulani',
        'APC- Buhari': 'Hausa-Fulani',
        'PDP-Goodluck Jonathan': 'Minority',
        'APC-Muhammadu Buhari': 'Hausa-Fulani',
        'PDP-Atiku Abubakar': 'Hausa-Fulani',
        'APC-Bola Tinubu': 'Yoruba',
        'PDP-Atiku Abubakar': 'Hausa-Fulani',
        'LP-Peter Obi': 'Igbo',
        'NNPP-Rabiu Kwankwaso': 'Hausa-Fulani'
    }

    print("=" * 80)
    print("NIGERIAN ELECTION TRIBAL VOTING ANALYSIS")
    print("=" * 80)

    # 1. Calculate voting percentages by tribe for each candidate
    print("\n1. TRIBAL VOTING PATTERNS BY CANDIDATE\n")

    for tribe in df['major_tribe'].unique():
        print(f"\n{tribe.upper()} STATES:")
        print("-" * 60)

        tribe_data = df[df['major_tribe'] == tribe]

        # Sum votes across all states of this tribe
        vote_cols = [col for col in df.columns if col not in ['state', 'major_tribe']]
        tribe_votes = tribe_data[vote_cols].sum()

        # Calculate percentages
        total_votes = tribe_votes.sum()
        tribe_percentages = (tribe_votes / total_votes * 100).round(2)

        # Sort by percentage
        sorted_votes = tribe_percentages.sort_values(ascending=False)

        for candidate, pct in sorted_votes.head(10).items():
            votes = int(tribe_votes[candidate])
            ethnicity = candidate_ethnicity.get(candidate, 'Unknown')
            match = "✓ SAME" if ethnicity == tribe else ""
            print(f"  {candidate:35} {pct:6.2f}% ({votes:,} votes) [{ethnicity}] {match}")

    # 2. Calculate "own tribe" voting preference
    print("\n\n2. OWN-TRIBE VOTING PREFERENCE\n")
    print("-" * 80)

    own_tribe_stats = []

    for tribe in df['major_tribe'].unique():
        tribe_data = df[df['major_tribe'] == tribe]
        vote_cols = [col for col in df.columns if col not in ['state', 'major_tribe']]
        tribe_votes = tribe_data[vote_cols].sum()

        # Sum votes for own-tribe candidates
        own_tribe_votes = sum([tribe_votes[cand] for cand, eth in candidate_ethnicity.items()
                               if eth == tribe and cand in tribe_votes.index])

        # Sum votes for other-tribe candidates
        other_tribe_votes = sum([tribe_votes[cand] for cand, eth in candidate_ethnicity.items()
                                 if eth != tribe and cand in tribe_votes.index])

        total = own_tribe_votes + other_tribe_votes
        own_pct = (own_tribe_votes / total * 100) if total > 0 else 0
        other_pct = (other_tribe_votes / total * 100) if total > 0 else 0

        own_tribe_stats.append({
            'Tribe': tribe,
            'Own-Tribe %': round(own_pct, 2),
            'Other-Tribe %': round(other_pct, 2),
            'Own-Tribe Votes': own_tribe_votes,
            'Other-Tribe Votes': other_tribe_votes,
            'Margin': round(own_pct - other_pct, 2)
        })

    own_tribe_df = pd.DataFrame(own_tribe_stats).sort_values('Own-Tribe %', ascending=False)
    print(own_tribe_df.to_string(index=False))

    print("\n\nKEY INSIGHTS:")
    print("-" * 80)
    for _, row in own_tribe_df.iterrows():
        if row['Own-Tribe %'] > 70:
            print(f"• {row['Tribe']}: VERY HIGH own-tribe voting ({row['Own-Tribe %']}%)")
        elif row['Own-Tribe %'] > 50:
            print(f"• {row['Tribe']}: Moderate own-tribe preference ({row['Own-Tribe %']}%)")
        else:
            print(f"• {row['Tribe']}: LOW own-tribe voting ({row['Own-Tribe %']}%) - more diverse voting")

    # 3. Cross-tribal voting analysis
    print("\n\n3. CROSS-TRIBAL VOTING PATTERNS\n")
    print("-" * 80)

    for tribe in df['major_tribe'].unique():
        tribe_data = df[df['major_tribe'] == tribe]
        vote_cols = [col for col in df.columns if col not in ['state', 'major_tribe']]
        tribe_votes = tribe_data[vote_cols].sum()

        print(f"\n{tribe} voters for OTHER tribe candidates:")

        other_tribe_candidates = [(cand, eth, tribe_votes[cand])
                                  for cand, eth in candidate_ethnicity.items()
                                  if eth != tribe and cand in tribe_votes.index]

        other_tribe_candidates.sort(key=lambda x: x[2], reverse=True)

        total_other = sum([x[2] for x in other_tribe_candidates])

        for cand, eth, votes in other_tribe_candidates[:5]:
            pct = (votes / total_other * 100) if total_other > 0 else 0
            print(f"  {cand:35} ({eth:15}) {votes:,} votes ({pct:.1f}% of other-tribe votes)")

    print("\n\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)