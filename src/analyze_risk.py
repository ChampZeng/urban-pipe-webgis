# src/analyze_risk.py
from pathlib import Path
import geopandas as gpd
import pandas as pd

DATA_DIR = Path("data")
OUT_DIR = Path("output")
OUT_DIR.mkdir(exist_ok=True)

PIPES_PATH = DATA_DIR / "pipes.geojson"
CONST_PATH = DATA_DIR / "constructions.geojson"
RISK_PIPES_OUT = DATA_DIR / "risk_pipes.geojson"
BUFFER_OUT = DATA_DIR / "construction_buffers.geojson"
SUMMARY_CSV = OUT_DIR / "risk_summary.csv"

BUFFER_RADIUS_M = 100


def main():
    pipes = gpd.read_file(PIPES_PATH)
    sites = gpd.read_file(CONST_PATH)

    # 1. 转至 UTM 49N (米) 生成 100 米施工警戒缓冲区
    pipes_m = pipes.to_crs("EPSG:32649")
    active_sites_m = sites[sites["status"] == "施工中"].to_crs("EPSG:32649").copy()

    buffers_m = active_sites_m.copy()
    buffers_m["geometry"] = buffers_m.geometry.buffer(BUFFER_RADIUS_M)

    # 2. 空间连接 (Spatial Join) 筛选受施工影响的管段
    joined = gpd.sjoin(
        pipes_m[["pipe_id", "geometry"]],
        buffers_m[["site_id", "geometry"]],
        how="inner",
        predicate="intersects",
    )
    affected_ids = set(joined["pipe_id"].unique())

    # 3. 计算风险评分与等级
    pipes["near_construction"] = pipes["pipe_id"].isin(affected_ids)

    def calc_score(row):
        score = 0
        if row["near_construction"]:
            score += 40
        if row["service_years"] >= 15:
            score += 30
        elif row["service_years"] >= 10:
            score += 15
        if row["material"] == "灰口铸铁":
            score += 20
        score += int(row["history_leaks"]) * 15
        return min(score, 100)

    pipes["risk_score"] = pipes.apply(calc_score, axis=1)
    pipes["risk_level"] = pd.cut(
        pipes["risk_score"],
        bins=[-1, 29, 59, 100],
        labels=["低风险", "中风险", "高风险"],
    ).astype(str)

    # 4. 转回 EPSG:4326 保存 GeoJSON（WebGIS 标准坐标）
    pipes.to_crs("EPSG:4326").to_file(RISK_PIPES_OUT, driver="GeoJSON")
    buffers_m.to_crs("EPSG:4326").to_file(BUFFER_OUT, driver="GeoJSON")

    # 5. 输出 CSV 汇总报表（utf-8-sig 编码，Windows Excel 直接双击不乱码）
    summary = (
        pipes.groupby("risk_level", as_index=False)
        .agg(
            管段数量=("pipe_id", "count"),
            总长度_米=("length_m", "sum"),
            平均服役年限=("service_years", "mean"),
        )
    )
    summary["总长度_米"] = summary["总长度_米"].round(1)
    summary["平均服役年限"] = summary["平均服役年限"].round(1)
    summary.to_csv(SUMMARY_CSV, index=False, encoding="utf-8-sig")

    print("=== 管网风险评估统计 ===")
    print(summary.to_string(index=False))
    print(f"\n空间成果已保存：{RISK_PIPES_OUT.resolve()}")
    print(f"统计报表已保存：{SUMMARY_CSV.resolve()}")


if __name__ == "__main__":
    main()