import sys
import termios
import tty

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Empty

def get_key():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch

class TankTeleopNode(Node):
    def __init__(self):
        super().__init__('tank_teleop_node')

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.fire_pub = self.create_publisher(Empty, 'fire', 10)
        self.show_score_pub = self.create_publisher(Empty, '/show_score', 10)

        self.linear_speed = 1.0
        self.angular_speed = 0.75

    def loop(self):
        print("Tank vezérlés indítva. Használd a WASD gombokat a mozgáshoz, és az 'ENTER' gombot a lövéshez. Kilépés: Ctrl+C")
        try:
            while rclpy.ok():
                key = get_key()

                if key == '\x03':  # Ctrl+C
                    break
                twist = Twist()
                if key == 'w':
                    twist.linear.x = self.linear_speed
                elif key == 's':
                    twist.linear.x = -self.linear_speed
                elif key == 'a':
                    twist.angular.z = self.angular_speed
                elif key == 'd':
                    twist.angular.z = -self.angular_speed
                elif key == ' ':
                    twist.linear.x = 0.0
                    twist.angular.z = 0.0
                elif key == 'm':
                    self.fire_pub.publish(Empty())
                    self.get_logger().info("Lövés!")
                    continue
                elif key == 'g':
                    self.show_score_pub.publish(Empty())
                    self.get_logger().info("Eredmény lekérése...")
                    continue
                else:
                    twist.linear.x = 0.0
                    twist.angular.z = 0.0

                self.cmd_pub.publish(twist)
        except KeyboardInterrupt:
            pass
        finally:
            twist = Twist()
            self.cmd_pub.publish(twist)
            print("\nTank vezérlés leállítva.")

def main(args=None):
    rclpy.init(args=args)
    node = TankTeleopNode()
    node.loop()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()