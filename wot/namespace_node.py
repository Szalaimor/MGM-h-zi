import rclpy
from rclpy.node import Node
from std_msgs.msg import String 

class NameSpaceNode(Node):
    def __init__(self):
        super().__init__('name_space_node')
        
        #ez kell ahhoz, hogy tudjak custom nevet adni a tanknak
        self.declare_parameter('custom_name', '')
        self.custom_name = self.get_parameter('custom_name').get_parameter_value().string_value


        #ha nem adom meg saját nevet, akkor a namespace-t használja
        if self.custom_name == '':
            self.custom_name = self.get_namespace().strip('/') or 'default_ns'
        
        
        self.publisher_ = self.create_publisher(String, 'status', 1)
        self.publisher_identity = self.create_publisher(String, '/tank_identity', 1)
        timer_period = 1.0
        self.timer = self.create_timer(timer_period, self.timer_callback)
      
    def timer_callback(self):
        msg = String()
        ns = self.get_namespace().strip('/') or 'default_ns'
        msg.data = f"{self.custom_name}({ns}) tank is alive"
        self.publisher_.publish(msg)
        self.publisher_identity.publish(msg)
        self.get_logger().info(f'Publishing: "{msg.data}"')

def main(args=None):
    rclpy.init()
    name_space_node = NameSpaceNode()
    rclpy.spin(name_space_node)
    name_space_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()