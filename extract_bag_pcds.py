import sys
import struct
import os
import numpy as np
import open3d as o3d
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

def read_points_from_msg(msg):
    """Unpacks binary PointCloud2 fields directly into a Nx3 numpy coordinate matrix"""
    fmt = 'fff'  # x, y, z floats
    points = []
    
    # Unpack via explicit binary byte stepping
    for i in range(0, len(msg.data), msg.point_step):
        x, y, z = struct.unpack_from(fmt, msg.data, offset=i)
        if not np.isnan(x) and not np.isnan(y) and not np.isnan(z):
            points.append([x, y, z])
            
    return np.array(points, dtype=np.float32)

def main(bag_path, output_dir="extracted_pcds", max_frames=50):
    print(f"--- 3D LiDAR Extraction Studio ---")
    print(f"Opening Dataset Storage: {bag_path}")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize Sequential Reader Subsystem
    reader = rosbag2_py.SequentialReader()
    storage_id = "mcap" if "mcap" in bag_path else "sqlite3"
    storage_options = rosbag2_py.StorageOptions(uri=bag_path, storage_id=storage_id)
    converter_options = rosbag2_py.ConverterOptions(
        input_serialization_format="cdr", output_serialization_format="cdr"
    )
    reader.open(storage_options, converter_options)
    
    # Map topics and namespaces
    topic_types = reader.get_all_topics_and_types()
    type_map = {topic.name: topic.type for topic in topic_types}
    
    lidar_topic = None
    for topic in type_map:
        if "cloud" in topic or "lidar" in topic or "pointcloud" in topic or "scan" in topic:
            lidar_topic = topic
            break
            
    if not lidar_topic:
        print("❌ Could not automatically locate a PointCloud2 data stream.")
        return
        
    print(f"Targeting Stream Source : {lidar_topic}")
    print(f"Extraction Limit        : {max_frames} frames (to prevent disk flooding)\n")
    print("[Extracting frames asynchronously...]")
    
    frame_idx = 0
    pcd = o3d.geometry.PointCloud()

    while reader.has_next() and frame_idx < max_frames:
        topic, data, timestamp = reader.read_next()
        if topic == lidar_topic:
            msg_type = get_message(type_map[topic])
            msg = deserialize_message(data, msg_type)
            
            xyz = read_points_from_msg(msg)
            if len(xyz) == 0:
                continue
                
            # Populate Open3D point configuration geometry 
            pcd.points = o3d.utility.Vector3dVector(xyz)
            
            # Export frame straight to standalone PCD file
            filename = os.path.join(output_dir, f"frame_{frame_idx:04d}.pcd")
            o3d.io.write_point_cloud(filename, pcd)
            
            frame_idx += 1
            print(f" -> Exported Frame #{frame_idx:03d} | Extracted Points: {len(xyz)} -> {filename}")

    print("\n================ EXTRACTION COMPLETE ================")
    print(f"Successfully processed and stored {frame_idx} files into: ./{output_dir}/")
    print("=====================================================")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 lidar_viewer.py <path_to_rosbag_folder_or_mcap>")
    else:
        main(sys.argv[1])