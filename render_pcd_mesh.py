import sys
import open3d as o3d
import numpy as np
import plotly.graph_objects as go

def visualize_pcd_in_browser(pcd_path):
    print(f"Reading point cloud file: {pcd_path}")
    pcd = o3d.io.read_point_cloud(pcd_path)
    points = np.asarray(pcd.points)
    
    if len(points) == 0:
        print("Point cloud is empty!")
        return

    # Subsample slightly if the cloud is massive (speeds up browser rendering)
    if len(points) > 20000:
        indices = np.random.choice(len(points), 20000, replace=False)
        points = points[indices]

    x, y, z = points[:, 0], points[:, 1], points[:, 2]

    # Create a 3D Scatter Plot with a high-contrast terrain color scheme
    fig = go.Figure(data=[go.Scatter3d(
        x=x, y=y, z=z,
        mode='markers',
        marker=dict(
            size=1.5,
            color=z,                # Color mapped to height (Z-axis)
            colorscale='Viridis',   # Smooth engineering color spectrum
            opacity=0.8
        )
    )])

    # Keep layout aspect ratios realistic for spatial data
    fig.update_layout(
        title=f"3D LiDAR Scan Frame: {pcd_path}",
        scene=dict(
            xaxis=dict(title='X (Meters)'),
            yaxis=dict(title='Y (Meters)'),
            zaxis=dict(title='Z (Meters)'),
            aspectmode='data'
        ),
        margin=dict(r=0, l=0, b=0, t=40)
    )

    # Save as interactive HTML and launch it
    output_html = "lidar_interactive_view.html"
    fig.write_html(output_html)
    print(f"\n✨ Interactive HTML generated successfully: {output_html}")
    print("👉 If on WSL, locate this file in Windows and open it in your browser to inspect!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 visualize_html.py extracted_pcds/frame_0000.pcd")
    else:
        visualize_pcd_in_browser(sys.argv[1])