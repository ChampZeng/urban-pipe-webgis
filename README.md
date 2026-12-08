
基于开源地理数据与 Python 空间分析栈搭建的城市管网自动化风险评估与交互式可视化原型，适用于智慧水务、燃气及线性工程巡检场景。

## 核心功能
- **空间数据自动化处理**：基于 `GeoPandas` / `Shapely` 完成 `EPSG:4326` 与 `EPSG:32649` 投影转换、精确管长量算及施工点 100m 缓冲区空间连接（Spatial Join）。
- **多因子风险评分**：综合第三方施工距离、管龄、管材与历史故障次数，自动输出高/中/低风险分级及 CSV 统计报表。
- **Web 交互可视化**：基于 `Folium` 实现分级着色、属性弹窗、图层控制与风险警戒区叠加。

## 快速运行（Windows PowerShell）
pip install -r requirements.txt
python run_pipeline.py
Start-Process output\pipe_risk_map.html