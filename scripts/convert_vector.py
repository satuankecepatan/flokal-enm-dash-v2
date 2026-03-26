import os
import geopandas as gpd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)

RAW_SHP_DIR = os.path.join(BASE_DIR, "data_raw", "shapefiles")
WEB_DATA_DIR = os.path.join(BASE_DIR, "docs", "web_data")

os.makedirs(WEB_DATA_DIR, exist_ok=True)

def convert_shapefiles_to_geojson():
    print("Starting vector conversion.")
    
    if not os.path.exists(RAW_SHP_DIR):
        print(f"Directory not found: {RAW_SHP_DIR}.")
        return
    
    shapefiles = [f for f in os.listdir(RAW_SHP_DIR) if f.endswith('.shp')]

    if not shapefiles:
        print("No shapefiles found to convert.")
        return
    
    for shp in shapefiles:
        shp_path = os.path.join(RAW_SHP_DIR, shp)
        base_name = os.path.splitext(shp)[0]
        geojson_name = f"{base_name}.geojson"
        out_path = os.path.join(WEB_DATA_DIR, geojson_name)

        print(f"\nProcessing {shp}...")

        gdf = gpd.read_file(shp_path)

        if gdf.crs != "EPSG:4326":
            print(f"Reprojecting from {gdf.crs} to EPSG:4326...")
            gdf = gdf.to_crs(epsg=4326)

        print("Simplifying geometry to keep the web map fast...")
        gdf['geometry'] = gdf['geometry'].simplify(tolerance=0.001, preserve_topology=True)

        gdf.to_file(out_path, driver="GeoJSON")

        file_size_kb = os.path.getsize(out_path) / 1024
        print(f"Saved: {geojson_name} ({file_size_kb:.2f} KB)")

    print("\nAll vector conversions complete.")

if __name__ == "__main__":
    convert_shapefiles_to_geojson()
