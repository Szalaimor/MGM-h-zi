import math
import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from geometry_msgs.msg import Point
from std_msgs.msg import Empty, String
from gazebo_msgs.srv import DeleteEntity
from rclpy.time import Time
from rclpy.duration import Duration

import tf2_ros
from tf_transformations import euler_from_quaternion

def get_team_from_ns(ns: str) -> str:
    """
    1. csapat: tank1-10
    2. csapat: tank11-20
    """
    try:
        idx = int(ns.replace('tank', ''))
    except ValueError:
        return '0'

    if 1 <= idx <= 10:
        return 'team_1'
    elif 11 <= idx <= 20:
        return 'team_2'
    else:
        return '0'

class ShootingNode(Node):
    def __init__(self):
        super().__init__('shooting_node')

        self.ns = self.get_namespace().strip('/') or 'tank'
        self.get_logger().info(f"ShootingNode elindult a tankodnál: {self.ns}")

        self.range = self.declare_parameter('shooting_range', 3.0).get_parameter_value().double_value
        self.hit_radius = self.declare_parameter('hit_radius', 0.5).get_parameter_value().double_value
        self.tank_count = self.declare_parameter('tank_count', 20).get_parameter_value().integer_value

        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        self.sub_fire = self.create_subscription(
            Empty,
            'fire',
            self.on_fire,
            10
        )

        self.pub_marker = self.create_publisher(Marker, '/shots', 10)

        # Gazebo szolgáltatás kliens a tank eltávolításához, megvárni amíg elérhető lesz
        self.delete_cli = self.create_client(DeleteEntity, '/delete_entity')
        self.delete_cli.wait_for_service()

        self.kill_pub = self.create_publisher(String, '/tank_destroyed', 10)

    def is_enemy(self, shooter_ns: str, target_ns: str) -> bool:
        shooter_team = get_team_from_ns(shooter_ns)
        target_team = get_team_from_ns(target_ns)

        if shooter_team == '0' or target_team == '0':
            return False
        
        return shooter_team != target_team

    def on_fire(self, msg):
        self.get_logger().info(f"[{self.ns}] FIRE RECEIVED!")
        try:
             # Tank pozíció és orientáció lekérése a legfrissebb TF alapján
            tf = self.tf_buffer.lookup_transform(
                'map',
                f'{self.ns}/base_footprint',
                Time()
                ) 
            
        except Exception as e:
            self.get_logger().error(f"Nem sikerült lekérni a transformot: {e}")
            return
        
        tx = tf.transform.translation.x
        ty = tf.transform.translation.y
        q = tf.transform.rotation
        yaw = euler_from_quaternion([q.x, q.y, q.z, q.w])[2]

        dir_x = math.cos(yaw)
        dir_y = math.sin(yaw)

        hit_ns, hit_dist = self.find_hit((tx, ty), (dir_x, dir_y))

        if hit_ns:
            if self.is_enemy(self.ns, hit_ns):
                self.get_logger().info(f'Talált tank: {hit_ns} távolság: {hit_dist:.2f} m')

            else:
                self.get_logger().info(f'Ez egy csapat játék, Nincs Friendly Fire: {hit_ns} (csapat azonos: {get_team_from_ns(self.ns)})')        
        
        else:
            self.get_logger().info('Nem talált tankot a lövés!')

        self.get_logger().info(f"[{self.ns}] Marker publish, dist={hit_dist:.2f}")
        self.publish_shot_marker((tx, ty), (dir_x, dir_y), hit_dist)

        if hit_ns and self.is_enemy(self.ns, hit_ns):
            self.remove_tank(hit_ns)
            msg = String()
            msg.data = f'{hit_ns};{self.ns}'
            self.kill_pub.publish(msg)

    def find_hit(self, origin, direction):
        ox, oy, = origin
        dir_x, dir_y = direction

        shortest_t = self.range
        hit_ns = None

        for i in range(1, self.tank_count + 1):
            other_ns = f'tank{i}'
            
            if other_ns == self.ns:
                continue

            try:
                tf = self.tf_buffer.lookup_transform(
                    'map',
                    f'{other_ns}/base_footprint',
                    Time()
                )
            except Exception:
                continue

            px = tf.transform.translation.x
            py = tf.transform.translation.y

            vx = px - ox
            vy = py - oy

            t = vx * dir_x + vy * dir_y
            if t < 0 or t > self.range:
                continue #mögöttünk vagy túl messze

            perp_dist_x = vx - t * dir_x
            perp_dist_y = vy - t * dir_y
            perp_dist_sq = perp_dist_x**2 + perp_dist_y**2

            if perp_dist_sq <= self.hit_radius**2 and t< shortest_t:
                shortest_t = t
                hit_ns = other_ns

        if hit_ns is None:
            return None, self.range
        else:
            return hit_ns, shortest_t
        
    def publish_shot_marker(self, origin, direction, distance):
        ox, oy = origin
        dir_x, dir_y = direction

        msg = Marker()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.ns = f'{self.ns}_shots'
        msg.id = int(self.get_clock().now().nanoseconds % 1e9)
        msg.type = Marker.LINE_STRIP
        msg.action = Marker.ADD

        msg.scale.x = 0.1
        msg.color.a = 1.0
        msg.color.r = 0.0
        msg.color.g = 1.0
        msg.color.b = 0.0

        p0 = Point()
        p0.x = ox
        p0.y = oy
        p0.z = 0.2

        p1 = Point()
        p1.x = ox + dir_x * distance
        p1.y = oy + dir_y * distance
        p1.z = 0.2

        msg.points = [p0, p1]

        msg.lifetime = Duration(seconds=1.0).to_msg()
        self.pub_marker.publish(msg)

    def remove_tank(self, tank_ns):
        entity_name = f'burger_{tank_ns}'
        req = DeleteEntity.Request()
        req.name = entity_name
        self.delete_cli.call_async(req)

def main(args=None):
    rclpy.init(args=args)
    node = ShootingNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


