import rclpy
from rclpy.node import Node
from wot_interfaces.srv import Claimtank

class ClaimTankOnce(Node):
    def __init__(self):
        super().__init__('claim_tank_once')

        self.claims = {}

        self.srv = self.create_service(
            Claimtank,
            'claim_tank',
            self.handle_claim
        )
        self.get_logger().info("Claimtank szolgáltatás elindult.")

    def handle_claim(self, request, response):
        tank = request.tank_ns
        user = request.user

        if request.release:
            owner = self.claims.get(tank)
            if owner is None:
                response.success = False
                response.owner = ''
                response.message = f"A(z) '{tank}' tank nincs lefoglalva."
            elif owner != user:
                response.success = False
                response.owner = owner
                response.message = f"A(z) '{tank}' tankot már lefoglalta '{owner}'."
            else:
                del self.claims[tank]
                response.success = True
                response.owner = ''
                response.message = f"A(z) '{tank}' tank sikeresen felszabadítva."
            return response
        
        owner = self.claims.get(tank)
        if owner is None:
            self.claims[tank] = user
            response.success = True
            response.owner = user
            response.message = f"A(z) '{tank}' tank sikeresen lefoglalva '{user}' által."
        else:
            response.success = False
            response.owner = owner
            response.message = f"A(z) '{tank}' tankot már lefoglalta '{owner}'."
        return response
    
def main(args=None):
    rclpy.init(args=args)
    node = ClaimTankOnce()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()