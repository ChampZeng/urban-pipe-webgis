# src/build_pipes.py
from pathlib import Path
import numpy as np
import geopandas as gpd
from shapely.geometry import Point

DATA_DIR = Path("data")
RAW_ROADS = DATA_DIR / "raw_roads.geojson"
PIPES_OUT = DATA_DIR / "pipes.geojson"
CONST_OUT = DATA_DIR / "constructions.geojson"

rng = np.random.default_rng(42)


def main():
    roads = gpd.read_file(RAW_ROADS)
    if roads.crs is None:
        roads = roads.set_crs("EPSG:4326")

    # 1. 构造供水管网业务字段
    n = len(roads)
    pipes = roads[["geometry"]].copy()
    pipes["pipe_id"] = [f"SZ-PIPE-{i+1:04d}" for i in range(n)]
    pipes["diameter_mm"] = rng.choice([200, 300, 400, 600, 800], size=n, p=[0.25, 0.30, 0.20, 0.15, 0.10])
    pipes["material"] = rng.choice(["球墨铸铁", "PE管", "钢管", "灰口铸铁"], size=n, p=[0.45, 0.25, 0.15, 0.15])
    pipes["install_year"] = rng.integers(1998, 2024, size=n)
    pipes["service_years"] = 2026 - pipes["install_year"]
    pipes["history_leaks"] = rng.choice([0, 1, 2, 3], size=n, p=[0.70, 0.18, 0.08, 0.04])

    # 先转换至深圳所在 UTM 49N 投影坐标系 (EPSG:32649)，单位为米，再计算管段长度
    pipes_proj = pipes.to_crs("EPSG:32649")
    pipes["length_m"] = pipes_proj.geometry.length.round(1)

    pipes.to_file(PIPES_OUT, driver="GeoJSON")
    print(f"管网数据已生成：{PIPES_OUT.resolve()}（共 {len(pipes)} 条管段）")

    # 2. 在管网覆盖范围内生成 20 个第三方施工点位
    minx, miny, maxx, maxy = pipes.total_bounds
    num_sites = 20
    site_points = [
        Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
        for _ in range(num_sites)
    ]
    constructions = gpd.GeoDataFrame(
        {
            "site_id": [f"SITE-{i+1:02d}" for i in range(num_sites)],
            "project_type": rng.choice(["地铁围挡施工", "道路开挖", "基坑支护", "顶管作业"], size=num_sites),
            "status": rng.choice(["施工中", "计划开工"], size=num_sites, p=[0.75, 0.25]),
        },
        geometry=site_points,
        crs="EPSG:4326",
    )
    constructions.to_file(CONST_OUT, driver="GeoJSON")
    print(f"第三方施工点位已生成：{CONST_OUT.resolve()}（共 {len(constructions)} 处）")


if __name__ == "__main__":
    main()