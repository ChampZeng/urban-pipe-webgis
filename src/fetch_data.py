# src/fetch_data.py
from pathlib import Path
import osmnx as ox

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
OUT_PATH = DATA_DIR / "raw_roads.geojson"

# 深圳南山中心点坐标 (纬度, 经度)
CENTER_POINT = (22.5431, 113.9465)
DIST_METERS = 1200


def main():
    print("正在从 OpenStreetMap 拉取深圳片区路网...")
    G = ox.graph_from_point(CENTER_POINT, dist=DIST_METERS, network_type="drive")
    edges = ox.graph_to_gdfs(G, nodes=False, edges=True).reset_index()

    keep_cols = [c for c in ["name", "highway", "length", "geometry"] if c in edges.columns]
    gdf = edges[keep_cols].copy()
    for col in ["name", "highway"]:
        if col in gdf.columns:
            gdf[col] = gdf[col].astype(str)

    gdf = gdf.to_crs("EPSG:4326")
    gdf.to_file(OUT_PATH, driver="GeoJSON")
    print(f"拉取成功！共获取 {len(gdf)} 条道路线段，已保存至：{OUT_PATH.resolve()}")


if __name__ == "__main__":
    main()