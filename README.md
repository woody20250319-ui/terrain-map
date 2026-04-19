# Terrain Map - 地形等高线提取工具

基于高德地图 + Mapzen地形瓦片 + OpenStreetMap的在线地形分析工具。

## 功能

- 🏔️ 等高线生成（WGS84坐标系）
- 📍 高程点网格
- 🛣️ OSM道路/建筑/地块矢量数据
- 📐 DXF导出（AutoCAD兼容，多图层）
- 🎲 OBJ导出（3D地形网格）

## 在线使用

1. 配置高德地图API Key
2. 在地图上框选区域
3. 自动生成等高线
4. 获取OSM地图要素
5. 导出DXF/OBJ

## 部署

```bash
# 启动Overpass代理
python3 scripts/overpass_proxy.py &

# 启动Web服务
cd assets && python3 -m http.server 8090 &
```

## 技术栈

- 高德地图 JS API 2.0（GCJ-02坐标显示）
- Mapzen Terrain Tiles（WGS84高程数据）
- OpenStreetMap Overpass API（矢量地图数据）
- Three.js（3D预览）
- Delaunator（TIN三角网等高线生成）
