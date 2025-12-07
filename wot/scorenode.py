import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Empty
from std_srvs.srv import Trigger
import re

def get_team_from_ns(ns: str) -> str:
    """
    1. csapat: tank1-10
    2. csapat: tank11-20
    """
    
    m = re.search(r'tank(\d+)',ns)

    if not m:
        return '0'

    idx = int(m.group(1))
    
    if 1 <= idx <= 10:
        return 'team_1'
    elif 11 <= idx <= 20:
        return 'team_2'
    else:
        return '0'

class ScoreNode(Node):
    def __init__(self):
        super().__init__('score_node')

        self.team_1_score = 0
        self.team_2_score = 0

        self.death_sub = self.create_subscription(
            String,
            '/tank_destroyed',
            self.on_tank_destroyed,
            10
        )

        self.print_srv = self.create_service(
            Trigger,
            'print_scores',
            self.on_print_scores
        )

        self.show_score_sub = self.create_subscription(
            Empty,
            '/show_score',
            self.on_show_score,
            10
        )

        self.get_logger().info("[ScoreNode] Eredményjelző elindult.")

    def on_tank_destroyed(self, msg: String):
        dead_ns = msg.data.strip()
        dead_team = get_team_from_ns(dead_ns)

        if dead_team == 'team_1':
            self.team_1_score +=1
            reason = f"{dead_ns} (team 1) megsemmisült."

        elif dead_team == 'team_2':
            self.team_2_score +=1
            reason = f"{dead_ns} (team 2) megsemmisült."
        else:
            self.get_logger().warning(f"[ScoreNode] Ismeretlen csapat a tankhoz: {dead_ns}")
            return
        self.get_logger().info(self._format_score(prefix=f"Kill! {reason}"))

    def on_print_scores(self, request, response):
        text = self._format_score(prefix="Aktuális eredmény:")
        self.get_logger().info(text)

        response.success = True
        response.message = text
        return response
    
    def _format_score(self, prefix: str = "") -> str:
        core = f"TEAM 1: {self.team_1_score}  |  TEAM 2: {self.team_2_score}"  
        if prefix:
            return f"{prefix}\n{core}"
        return core
    
    def on_show_score(self, msg: Empty):
        text = self._format_score(prefix="Aktuális eredmény: (g)")
        self.get_logger().info(text)
    
def main(args=None):
    rclpy.init(args=args)
    score_node = ScoreNode()
    rclpy.spin(score_node)
    score_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
            