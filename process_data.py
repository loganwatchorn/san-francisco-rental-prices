import pandas as pd
import numpy as np

df = pd.read_csv('data/san-francisco-zori-by-zip-code.csv')

date_columns = [col for col in df.columns if col.startswith('20')]

rows = []
for _, row in df.iterrows():
    zip_code = row['ZipCode']
    for date_col in date_columns:
        zori_value = row[date_col]
        if pd.notna(zori_value):
            month = date_col[:7]
            rows.append({
                'Month': month,
                'ZipCode': zip_code,
                'ZORI': zori_value
            })

df_monthly = pd.DataFrame(rows)
df_monthly.to_csv('data/zori-per-zip-per-month.csv', index=False)

df_monthly['MonthOnly'] = df_monthly['Month'].str[-2:]
df_aggregated = df_monthly.groupby(['ZipCode', 'MonthOnly'])['ZORI'].mean().reset_index()
df_aggregated.rename(columns={'MonthOnly': 'Month'}, inplace=True)
df_aggregated.to_csv('data/zori-per-zip-per-month-aggregated.csv', index=False)

print("Generated zori-per-zip-per-month.csv")
print("Generated zori-per-zip-per-month-aggregated.csv")