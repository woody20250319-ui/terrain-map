---
name: terrain-map
description: Terrain contour extraction tool with OSM map features. Generate contour lines, elevation points, road/building/landuse overlays from any area on the map. Export to DXF (AutoCAD) and OBJ (3D mesh). Use when user wants to extract topographic data, generate contour maps, get terrain elevation data, or create DXF terrain files for CAD.
---

# Terrain Map - 地形等高线提取工具

A web-based terrain analysis tool that extracts elevation data and generates contour lines with map features.

## Features

- **Contour Lines**: Generate topographic contour lines from Mapzen terrain tiles (WGS84)
- **Elevation Points**: Grid-based spot elevation points with labels
- **OSM Map Features**: Roads, buildings, landuse parcels from OpenStreetMap
- **DXF Export**: AutoCAD-compatible DXF with separate layers (CONTOUR, CONTOUR_MAJOR, ROAD_MAIN, ROAD_SECONDARY, ROAD_MINOR, BUILDING, LANDUSE, ELEV_PTS, BOUNDARY, LABELS)
- **OBJ Export**: 3D terrain mesh for visualization
- **Coordinate System**: WGS84 throughout (AMap GCJ-02 display with auto-conversion)

## Quick Start

### 1. Start the server

```bash
cd ~/.openclaw/workspace/skills/terrain-map/assets
# Start Overpass API proxy (port 8091)
python3 scripts/overpass_proxy.py &
# Start web server (port 8090)
python3 -m http.server 8090 &
```

### 2. Open in browser

Navigate to `http://<server-ip>:8090/assets/index.html`

### 3. Configure

- Fill in AMap JS API Key (search `AMAP_KEY` in index.html)
- Set security code (`securityJsCode`)

### 4. Usage

1. Draw a rectangle on the map (click "框选区域")
2. Wait for elevation data to load and contour lines to generate
3. Click "获取地图要素" to fetch OSM roads/buildings/landuse
4. Select export options (contour lines, elevation points)
5. Export to DXF or OBJ

## Architecture

### Coordinate System Handling

- **AMap display**: GCJ-02 (火星坐标), auto-converted from WGS84
- **OSM data**: WGS84 native, converted to GCJ-02 only for map display
- **DXF export**: All WGS84, consistent coordinate system
- **Terrain tiles**: WGS84 (Mapzen/Mapbox), tile indices calculated from WGS84 bounds

### Data Sources

| Data | Source | Notes |
|------|--------|-------|
| Elevation | Mapzen Terrain Tiles | Free, no API key, Terrarium encoding |
| Roads/Buildings | OpenStreetMap (Overpass API) | Free, via local proxy with cache |
| Map Display | AMap JS API 2.0 | Requires API key |

### File Structure

```
terrain-map/
├── SKILL.md
├── assets/
│   └── index.html          # Single-file web app (all-in-one)
└── scripts/
    └── overpass_proxy.py   # Local Overpass API proxy with caching
```

## Configuration

### Ports

- **8090**: Web server (main UI)
- **8091**: Overpass API proxy

### Crontab (auto-start on reboot)

```
@reboot cd /path/to/terrain-map/assets && python3 scripts/overpass_proxy.py >> /tmp/overpass_proxy.log 2>&1 &
@reboot cd /path/to/terrain-map/assets && python3 -m http.server 8090 &
```

### Firewall

Open TCP ports 8090 and 8091 on your server's security group.

## DXF Layer Reference

| Layer | Color | Content |
|-------|-------|---------|
| CONTOUR | Green | Minor contour lines |
| CONTOUR_MAJOR | Red | Major contour lines with elevation labels |
| ROAD_MAIN | Red | Motorway, trunk, primary, secondary roads |
| ROAD_SECONDARY | Green | Tertiary, residential roads |
| ROAD_MINOR | White | Service, footway, path roads |
| BUILDING | Magenta | Building footprints (closed polygons) |
| LANDUSE | Cyan | Land use boundaries (closed polygons) |
| ELEV_PTS | Blue | Elevation point markers + labels |
| BOUNDARY | Yellow | Selection rectangle boundary |
| LABELS | Blue | Text labels for contours |
