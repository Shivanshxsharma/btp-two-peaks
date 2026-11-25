"""
prep_emarc.py - cleans the Prayas eMARC 15-minute household data into a compact file.

Source: Prayas (Energy Group), "Processed data", eMARC, Harvard Dataverse,
doi:10.7910/DVN/YJ5SP1, CC0 1.0. 115 homes in Maharashtra and Uttar Pradesh,
Jan 2018 - Jun 2020. 'Mainline' = whole-house meter, 'appliance' = second meter on one appliance (the AC in AC homes).

Output: ../data/emarc/mainline_hourly.parquet-like CSV with one row per
(household, date, hour): mean kW over the four 15-minute blocks.
Run once:  python prep_emarc.py
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data', 'emarc')


def main():
    info = pd.read_csv(os.path.join(D, 'household_info.tab'), sep='\t')
    main_ids = info[['deploymentid', 'householdid', 'Deploymenttype', 'Region', 'Householdtype']]   # mainline AND appliance meters
    df = pd.read_csv(os.path.join(D, 'load_blocks.csv'), encoding='utf-8-sig',
                     names=['deploymentid', 'block', 'date', 'kw'], header=0)
    df = df[df['deploymentid'].isin(main_ids['deploymentid'])]
    df['date'] = pd.to_datetime(df['date'], format='%m/%d/%Y')
    df['hour'] = df['block'] // 4                            # blocks 0..95 -> hours 0..23
    h = df.groupby(['deploymentid', 'date', 'hour'], as_index=False).agg(kw=('kw', 'mean'), n=('kw', 'size'))
    h = h[h['n'] == 4].drop(columns='n')                     # keep hours with all four blocks
    h = h.merge(main_ids, on='deploymentid')
    out = os.path.join(D, 'mainline_hourly.csv')
    h.to_csv(out, index=False)
    print('rows', len(h), '->', out)
    # coverage summary
    h['year'] = h['date'].dt.year
    full = h.groupby(['Region', 'year', 'deploymentid', 'date']).size().reset_index(name='hrs')
    full = full[full['hrs'] == 24]
    cov = full.groupby(['Region', 'year']).agg(homes=('deploymentid', 'nunique'), home_days=('date', 'size'))
    print(cov)
    ac = h[h['Householdtype'] == 'With Air Conditioners'].groupby('Region')['deploymentid'].nunique()
    print('AC homes by region:\n', ac)


if __name__ == '__main__':
    main()
