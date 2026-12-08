# run_pipeline.py
import subprocess
import sys

STEPS = [
    "src/fetch_data.py",
    "src/build_pipes.py",
    "src/analyze_risk.py",
    "src/render_map.py",
]

for script in STEPS:
    print(f"\n>>> 正在执行：{script}")
    subprocess.run([sys.executable, script], check=True)

print("\n全部流程执行完成！运行 Start-Process output\\pipe_risk_map.html 查看交互地图。")