import rclpy
from rclpy.node import Node
from std_msgs.msg import String 

class NameSpaceNode(Node):
    def __init__(self):
        super().__init__('name_space_node')
        self.publisher_ = self.create_publisher(String, 'status', 1)
        timer_period = 1.0
        self.timer = self.create_timer(timer_period, self.timer_callback)
      
    def timer_callback(self):
        msg = String()
        msg.data = f"self.get_namespace() tank is alive"
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')
        self.get_logger().info(msg.data)

def main(args=None):
    rclpy.init()
    name_space_node = NameSpaceNode()
    rclpy.spin(name_space_node)
    name_space_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()