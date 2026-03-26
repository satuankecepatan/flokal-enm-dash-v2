import os
import json
import folium
from folium import plugins
import branca.colormap as cm

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
WEB_DATA_DIR = os.path.join(BASE_DIR, "docs", "web_data")
DOCS_DIR = os.path.join(BASE_DIR, "docs")

os.makedirs(DOCS_DIR, exist_ok=True)

def build_map():
    print("Building the dashboard.")

    kalimantan_center = [-0.5, 114.0]
    m = folium.Map(
        location=kalimantan_center, 
        zoom_start=6, 
        tiles=None, # We'll add custom tiles below
        control_scale=True
    )

    folium.TileLayer(
        tiles='OpenStreetMap', 
        name='OpenStreetMap (Default)', 
        control=True
    ).add_to(m)

    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri',
        name='Esri Satellite',
        control=True,
        show=False # Hidden by default
    ).add_to(m)

    vector_layers = {
        "kalimantan_borders.geojson": "Kalimantan Provincial Borders",
        "peatlands.geojson": "Peatland Distribution"
    }

    for filename, layer_name in vector_layers.items():
        filepath = os.path.join(WEB_DATA_DIR, filename)
        if os.path.exists(filepath):
            folium.GeoJson(
                filepath,
                name=layer_name,
                style_function=lambda x: {
                    'fillColor': '#transparent',
                    'color': 'black' if 'Border' in layer_name else 'saddlebrown',
                    'weight': 2,
                    'fillOpacity': 0.1
                },
                show=True if 'Border' in layer_name else False
            ).add_to(m)
            print(f"  Added vector layer: {layer_name}")

    species_list = [
        "musa_acuminata", "musa_balbisiana", "musa_campestris", 
        "musa_borneensis", "musa_hirta", "musa_lawitiensis", 
        "musa_tuberculata", "musa_muluensis", "musa_flavida"
    ]

    raster_dir = os.path.join(WEB_DATA_DIR, "suitability_maps")

    first_species_added = False

    for species in species_list:
        png_path = os.path.join(raster_dir, f"{species}_suitability.png")
        json_path = os.path.join(raster_dir, f"{species}_bounds.json")
        
        # Proper relative URL for the browser from docs/index.html
        png_url = f"web_data/suitability_maps/{species}_suitability.png"

        if os.path.exists(png_path) and os.path.exists(json_path):
            with open(json_path, 'r') as f:
                bounds_data = json.load(f)
                bounds = bounds_data['bounds']

                display_name = species.replace("_", " ").capitalize()

                folium.raster_layers.ImageOverlay(
                    image=png_url,
                    bounds=bounds,
                    opacity=0.8,
                    name=f"<i>{display_name}</i> Suitability",
                    interactive=False, # True if you want clicking to trigger popups later
                    cross_origin=False,
                    show=not first_species_added # Only show the first one found by default
                ).add_to(m)

                first_species_added = True
                print(f"  Added ENM layer: {display_name}")

    colormap = cm.LinearColormap(
        colors=['#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'], # Viridis hex codes
        vmin=0.0, 
        vmax=1.0,
        caption='Habitat Suitability Score (0 = Unsuitable, 1 = Optimal)'
    )
    colormap.add_to(m)

    plugins.Fullscreen(position='topleft').add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)

    output_path = os.path.join(DOCS_DIR, "index.html")
    m.save(output_path)

    print(f"\nSuccess! Your dashboard has been generated at: {output_path}")

if __name__ == "__main__":
    build_map()