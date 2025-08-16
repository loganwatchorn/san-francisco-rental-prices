import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

df = pd.read_csv('data/zori-per-zip-per-month-aggregated.csv')
zip_names = pd.read_csv('data/zip-code-names.csv')
city_df = pd.read_csv('data/san-francisco-zori.csv')

heatmap_data = df.pivot(index='ZipCode', columns='Month', values='ZORI')

heatmap_data['avg_zori'] = heatmap_data.mean(axis=1)
heatmap_data = heatmap_data.sort_values('avg_zori')
heatmap_data = heatmap_data.drop('avg_zori', axis=1)

zip_name_dict = dict(zip(zip_names['ZipCode'], zip_names['Name']))
new_index = [f"{zip_name_dict.get(zip_code, 'Unknown')} ({zip_code})" for zip_code in heatmap_data.index]
heatmap_data.index = new_index

date_columns = [col for col in city_df.columns if col.startswith('20')]
city_monthly_data = []
for date_col in date_columns:
    month = date_col[5:7]
    zori_value = city_df.iloc[0][date_col]
    if pd.notna(zori_value):
        city_monthly_data.append({'Month': month, 'ZORI': zori_value})

city_monthly_df = pd.DataFrame(city_monthly_data)
city_aggregated = city_monthly_df.groupby('Month')['ZORI'].mean().reset_index()

city_row_data = []
for month in sorted(heatmap_data.columns):
    month_str = f"{month:02d}"
    city_month_data = city_aggregated[city_aggregated['Month'] == month_str]
    if not city_month_data.empty:
        city_row_data.append(city_month_data.iloc[0]['ZORI'])
    else:
        city_row_data.append(np.nan)

city_row = pd.DataFrame([city_row_data], index=['San Francisco (City-wide)'], columns=sorted(heatmap_data.columns))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 12), gridspec_kw={'height_ratios': [len(heatmap_data), 1]})

sns.heatmap(heatmap_data, cmap='RdYlBu_r', annot=False, fmt='.0f', 
            cbar_kws={'label': 'ZORI (Rent Index)'}, ax=ax1, vmax=4000)
ax1.set_title('San Francisco Rental Prices by Neighborhood and Month')
ax1.set_xlabel('')
ax1.set_ylabel('Neighborhood')

sns.heatmap(city_row, cmap='RdBu_r', annot=False, fmt='.0f',
            cbar_kws={'label': 'City-wide ZORI'}, ax=ax2)
ax2.set_xlabel('Month')
ax2.set_ylabel('')

plt.tight_layout()
plt.savefig('price-per-month.jpg', dpi=300, bbox_inches='tight')
plt.close()

print("Heatmap saved as price-per-month.jpg")

normalized_data = heatmap_data.copy()
for idx in normalized_data.index:
    row_data = normalized_data.loc[idx]
    row_min = row_data.min()
    row_max = row_data.max()
    if row_max > row_min:
        normalized_data.loc[idx] = (row_data - row_min) / (row_max - row_min)
    else:
        normalized_data.loc[idx] = 0.5

fig2, (ax3, ax4) = plt.subplots(2, 1, figsize=(14, 12), gridspec_kw={'height_ratios': [len(heatmap_data), 1]})

sns.heatmap(normalized_data, cmap='RdBu_r', annot=False, fmt='.2f', 
            cbar_kws={'label': 'Normalized ZORI (0=Cheapest Month, 1=Most Expensive Month)'}, ax=ax3, vmin=0, vmax=1)
ax3.set_title('San Francisco Rental Prices by Neighborhood and Month (Row-Normalized)')
ax3.set_xlabel('')
ax3.set_ylabel('Neighborhood')

city_normalized = city_row.copy()
city_min = city_row.iloc[0].min()
city_max = city_row.iloc[0].max()
if city_max > city_min:
    city_normalized.iloc[0] = (city_row.iloc[0] - city_min) / (city_max - city_min)
else:
    city_normalized.iloc[0] = 0.5

sns.heatmap(city_normalized, cmap='RdBu_r', annot=False, fmt='.2f',
            cbar_kws={'label': 'Normalized City-wide ZORI'}, ax=ax4, vmin=0, vmax=1)
ax4.set_xlabel('Month')
ax4.set_ylabel('')

plt.tight_layout()
plt.savefig('price-per-month-normalized.jpg', dpi=300, bbox_inches='tight')
plt.close()

print("Normalized heatmap saved as price-per-month-normalized.jpg")