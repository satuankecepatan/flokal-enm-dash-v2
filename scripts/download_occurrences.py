import os
import pandas as pd
from pygbif import occurrences as occ

def download_kalimantan_bananas():
    print("Querying GBIF for Musa species in Borneo...")
    results = occ.search(taxonKey=2760990, country=['ID', 'MY', 'BN'], hasCoordinate=True, limit=50000) # 2760900 is Musa
    records = results['results']
    df = pd.DataFrame(records)

    cols_to_keep = ['species', 'decimalLatitude', 'decimalLongitude', 'elevation', 'basisOfRecord', 'institutionCode']
    cols_present = [c for c in cols_to_keep if c in df.columns]
    df = df[cols_present]

    kalimantan_mask = ( # These numbers are the coordinates of Kalimantan
        (df['decimalLatitude'] >= -4.5) & 
        (df['decimalLatitude'] <= 4.5) & 
        (df['decimalLongitude'] >= 108.5) & 
        (df['decimalLongitude'] <= 119.0)
    )

    df_kalimantan = df[kalimantan_mask].dropna(subset=['species'])
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "..", "data_raw", "occurrence_records", "musa_kalimantan_gbif.csv")
    
    df_kalimantan.to_csv(output_path, index=False)

    print(f"Downloaded: {len(df_kalimantan)} banana coordinates for Kalimantan.")
    print(f"Species found: {df_kalimantan['species'].unique()}")

if __name__ == "__main__":
    download_kalimantan_bananas()