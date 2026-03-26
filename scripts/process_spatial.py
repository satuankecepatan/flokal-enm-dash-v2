import os
import json
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.warp import calculate_default_transform, reproject, Resampling
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)

RAW_DATA_DIR = os.path.join(BASE_DIR, "data_raw")
WEB_DATA_DIR = os.path.join(BASE_DIR, "docs", "web_data")

os.makedirs(WEB_DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(WEB_DATA_DIR, "suitability_maps"), exist_ok=True)

def process_vector_to_geojson(input_shp, output_name):
    print(f"Processing vector: {input_shp}...")
    gdf = gpd.read_file(input_shp)
    if gdf.crs != "EPSG:4326": # Standard
        gdf = gdf.to_crs(epsg=4326)
    
    out_path = os.path.join(WEB_DATA_DIR, output_name)
    gdf.to_file(out_path, driver="GeoJSON")
    print(f"Saved: {out_path}")

def process_raster_to_web_png(input_tif, species_name):
    print(f"Processing raster: {species_name}")
    png_path = os.path.join(WEB_DATA_DIR, "suitability_maps", f"{species_name}_suitability.png")
    bounds_path = os.path.join(WEB_DATA_DIR, "suitability_maps", f"{species_name}_bounds.json")

    with rasterio.open(input_tif) as src:
        dst_crs = 'EPSG:4326' # web standard
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds
        )

        destination_array = np.zeros((height, width), dtype=np.float32)

        reproject(
            source=rasterio.band(src, 1),
            destination=destination_array,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=transform,
            dst_crs=dst_crs,
            resampling=Resampling.bilinear
        )
        
        bounds = rasterio.transform.array_bounds(height, width, transform)
        folium_bounds = [[bounds[1], bounds[0]], [bounds[3], bounds[2]]]

        masked_array = np.ma.masked_where(
            (destination_array <= 0) | np.isnan(destination_array),
            destination_array
        )

        cmap = plt.get_cmap('viridis') # colormap
        colored_array = cmap(masked_array)

        colored_array[..., 3] = np.where(masked_array.mask, 0.0, 0.8) # 0.8 gives a slight opacity
        plt.imsave(png_path, colored_array)

        with open(bounds_path, 'w') as f:
            json.dump({"bounds": folium_bounds}, f)
        
        print(f"Saved PNG and Bounds for {species_name}.")

if __name__ == "__main__":
    dummy_shp_path = os.path.join(RAW_DATA_DIR, "shapefiles", "kalimantan_borders.shp")
    if os.path.exists(dummy_shp_path):
        process_vector_to_geojson(dummy, shp_path, "kalimantan_borders.geojson")
    else:
        print(f"Skipping vector processing: {dummy_shp_path} not found.")
    
    species_models = {
        "musa_acuminata": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_acuminata.tif"),
        "musa_balbisiana": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_balbisiana.tif"),
        "musa_campestris": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_campestris.tif"),
        "musa_borneensis": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_borneensis.tif"),
        "musa_hirta": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_hirta.tif"),
        "musa_lawitiensis": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_lawitiensis.tif"),
        "musa_tuberculata": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_tuberculata.tif"),
        "musa_muluensis": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_muluensis.tif"),
        "musa_flavida": os.path.join(RAW_DATA_DIR, "maxent_outputs", "musa_flavida.tif")
    }

    for species, tif_path in species_models.items():
        if os.path.exists(tif_path):
            process_raster_to_web_png(tif_path, species)
        else:
            print(f"Skipping raster processing: {tif_path} not found.")
            
    print("Spatial processing complete! Data is ready for the web dashboard.")