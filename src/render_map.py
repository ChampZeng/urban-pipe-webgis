# src/render_map.py
from pathlib import Path
import geopandas as gpd
import folium

DATA_DIR = Path("data")
OUT_DIR = Path("output")
OUT_DIR.mkdir(exist_ok=True)

RISK_PIPES_PATH = DATA_DIR / "risk_pipes.geojson"
CONST_PATH = DATA_DIR / "constructions.geojson"
BUFFER_PATH = DATA_DIR / "construction_buffers.geojson"
HTML_OUT = OUT_DIR / "pipe_risk_map1.html"

COLOR_MAP = {
    "高风险": "#d93025",
    "中风险": "#f29900",
    "低风险": "#188038",
}


def main():
    pipes = gpd.read_file(RISK_PIPES_PATH)
    sites = gpd.read_file(CONST_PATH)
    buffers = gpd.read_file(BUFFER_PATH)

    minx, miny, maxx, maxy = pipes.total_bounds
    center = [(miny + maxy) / 2, (minx + maxx) / 2]

    # 浅灰极简底图（最衬红橙绿管网）；可换成 m = folium.Map(location=center, zoom_start=15, tiles="OpenStreetMap")，想看卫星图换成 World_Imagery
    m = folium.Map(
        location=center,
        zoom_start=15,
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
    )

    # 图层 1：施工 100 米警戒缓冲区
    buf_group = folium.FeatureGroup(name="施工100米警戒区", show=True)
    folium.GeoJson(
        buffers,
        style_function=lambda _: {
            "fillColor": "#d93025",
            "color": "#d93025",
            "weight": 1,
            "fillOpacity": 0.15,
        },
        tooltip=folium.GeoJsonTooltip(fields=["site_id", "project_type"], aliases=["工地编号:", "施工类型:"]),
    ).add_to(buf_group)
    buf_group.add_to(m)

    # 图层 2：按风险等级分组加载管网
    for level in ["低风险", "中风险", "高风险"]:
        sub = pipes[pipes["risk_level"] == level]
        if sub.empty:
            continue
        fg = folium.FeatureGroup(name=f"{level}管段 ({len(sub)}条)", show=True)
        color = COLOR_MAP[level]
        weight = 4.5 if level == "高风险" else (3.0 if level == "中风险" else 2.0)

        folium.GeoJson(
            sub,
            style_function=lambda _, c=color, w=weight: {"color": c, "weight": w, "opacity": 0.9},
            popup=folium.GeoJsonPopup(
                fields=["pipe_id", "risk_level", "risk_score", "diameter_mm", "material", "service_years", "history_leaks", "near_construction"],
                aliases=["管段编号", "风险等级", "风险评分", "管径(mm)", "管材", "服役年限", "历史爆管", "近施工区"],
                localize=True,
                labels=True,
            ),
            tooltip=folium.GeoJsonTooltip(
                fields=["pipe_id", "risk_level", "risk_score"],
                aliases=["管段:", "等级:", "评分:"],
            ),
        ).add_to(fg)
        fg.add_to(m)

    # 图层 3：施工点位图标
    site_group = folium.FeatureGroup(name="第三方施工点位", show=True)
    for _, row in sites.iterrows():
        icon_color = "red" if row["status"] == "施工中" else "gray"
        popup_html = f"""
        <div style="min-width: 150px; white-space: nowrap; font-size: 13px; line-height: 1.6;">
            <b>{row['site_id']}</b><br>
            类型：{row['project_type']}<br>
            状态：{row['status']}
        </div>
        """
        folium.Marker(
            location=[row.geometry.y, row.geometry.x],
            popup=folium.Popup(popup_html, max_width=260),
            icon=folium.Icon(color=icon_color, icon="wrench", prefix="fa"),
        ).add_to(site_group)
    site_group.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    legend_html = """
    <div style="position: fixed; bottom: 28px; left: 28px; z-index: 9999;
                background: rgba(255,255,255,0.92); padding: 12px 16px;
                border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.18);
                font-size: 13px; line-height: 1.8;">
        <b>城市管网风险监测图例</b><br>
        <span style="color:#d93025;">━━</span> 高风险管段（≥60分）<br>
        <span style="color:#f29900;">━━</span> 中风险管段（30-59分）<br>
        <span style="color:#188038;">━━</span> 低风险管段（&lt;30分）<br>
        <span style="color:#d93025;">⬤</span> 施工100米警戒区
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    m.save(HTML_OUT)
    print(f"交互地图已生成：{HTML_OUT.resolve()}")


if __name__ == "__main__":
    main()