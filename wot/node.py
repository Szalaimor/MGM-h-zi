import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter, ParameterType
import copy
import math
from rclpy.duration import Duration
from rclpy.time import Time

from geometry_msgs.msg import Point, PoseStamped
from sensor_msgs.msg import PointCloud2, LaserScan
from sensor_msgs_py import point_cloud2 as pcl2
from std_msgs.msg import Header
from visualization_msgs.msg import MarkerArray, Marker

import tf2_ros
from tf2_sensor_msgs.tf2_sensor_msgs import do_transform_cloud


class WoTNode(Node):
    def __init__(self):
        super().__init__('wot_node')

     
        self.declare_parameter('map_frame', 'map')
        self.map_frame = self.get_parameter('map_frame').value
        self.namespace_list = ['tank1', 'tank2']
        self.pointlist_dict = {}

        
        self.pub_cloud = self.create_publisher(PointCloud2, '/cloud', 1)
        self.sub_list = []
        for ns in self.namespace_list:
            sub = self.create_subscription(LaserScan, f"{ns}/scan", self.scan_callback, 1)
            self.sub_list.append(sub)
        self.timer = self.create_timer(1.0, self.timer_callback)

        self.get_logger().info('wot_node elindult. map_frame={}'.format(self.map_frame))

       
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)


    def scan_callback(self, scan_msg: LaserScan):
     
        self.get_logger().info('Received LaserScan with {} ranges'.format(len(scan_msg.ranges)))
        new_points = []
        for i in range(len(scan_msg.ranges)):
            if scan_msg.range_min < scan_msg.ranges[i] < scan_msg.range_max:
                angle = scan_msg.angle_min + scan_msg.angle_increment * i
                x = scan_msg.ranges[i] * math.cos(angle)
                y = scan_msg.ranges[i] * math.sin(angle)
                z = 0.0
                new_points.append([x, y, z])
        self.pointlist_dict[scan_msg.header.frame_id] = new_points
   

    def publish_markers(self, markers: MarkerArray):
        self.marker_pub.publish(markers)
        self.get_logger().info('Published {} markers'.format(len(markers.markers)))

    def timer_callback(self):
        mapCloud = PointCloud2()
        for frame_id, points in self.pointlist_dict.items():
            self.get_logger().info(f"Frame_id: {frame_id}, cloud size: {len(points)}")

            cloud_header = Header()
            cloud_header.frame_id = frame_id
            cloud_header.stamp = self.get_clock().now().to_msg()
            localCloud = pcl2.create_cloud_xyz32(cloud_header, points)

            if self.tf_buffer.can_transform(self.map_frame, frame_id, rclpy.time.Time(), rclpy.duration.Duration(seconds=0.5)):
                trans_base2map = self.tf_buffer.lookup_transform(self.map_frame, frame_id, rclpy.time.Time())

                transformed_localCloud = do_transform_cloud(localCloud, trans_base2map)

                if mapCloud.width == 0:
                    mapCloud = transformed_localCloud
                else:
                    mapCloud = self.merge_pointclouds(mapCloud, transformed_localCloud)

        self.pub_cloud.publish(mapCloud)

def main(args=None):
    rclpy.init(args=args)
    wot_node = WoTNode()
    rclpy.spin(wot_node)
    wot_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()  
