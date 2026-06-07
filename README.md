# 3D LiDAR PCD Diagnostic Studio

A high-performance pipeline engineered to unpack high-density 3D LiDAR point clouds directly from **ROS 2 bag data streams (`sensor_msgs/msg/PointCloud2`)** offline. 

This toolkit implements a decoupled dual-stage pipeline designed specifically to **bypass heavy graphic server configurations (like RViz, OpenGL, or X11/Wayland forwarders inside virtualized environments like WSL2)** by extracting binary files asynchronously and translating them into dynamic web-accessible 3D spatial graphics.

---

## 🛠️ Pipeline Architecture

1. **`extract_bag_pcds.py` (Asynchronous Stream Unpacker):** Intersects raw sequential bag layers programmatically using `rosbag2_py`. It reads high-density data streams (e.g., `/livox/lidar`), unpacks binary struct point-step layouts, filters out invalid NaN points, and archives them as standalone `.pcd` data blocks.
2. **`render_pcd_mesh.py` (Browser-Based Web Graphics Engine):** Ingests structured `.pcd` arrays, downsamples coordinate footprints to preserve memory margins, and spins up an isolated, interactive WebGL-accelerated 3D coordinate chart utilizing Plotly.

---

## 🚀 Quick Start Guide

### 1. Install System Dependencies
```bash
pip install -r requirements.txt --break-system-packages