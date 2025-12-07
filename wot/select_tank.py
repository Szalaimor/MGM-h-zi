import subprocess
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from wot_interfaces.srv import Claimtank

from wot.tank_de_and_respawner import despawn_tank, respawn_tank  

class DeathNode(Node):
    def __init__(self, ns: str, custom_name: str,
                 rviz_proc: subprocess.Popen,
                 teleop_proc: subprocess.Popen):
        super().__init__('death_node')

        self.ns = ns
        self.custom_name = custom_name
        self.rviz_proc = rviz_proc
        self.teleop_proc = teleop_proc

        self.tank_names = {self.ns: self.custom_name}

        self.kill_sub = self.create_subscription(
            String,
            '/tank_destroyed',  
            self.on_tank_destroyed,
            10
        )

        self.get_logger().info(f"[DeathNode] Nézem, hogy élsz-e: {self.ns}, custom_name: {self.custom_name}")
        self.tank_names = {self.ns: self.custom_name}
        
        self.name_sub = self.create_subscription(
            String,
            '/tank_identity',
            self.on_name_status,
            10
        )


    def on_name_status(self, msg: String):
        text = msg.data.strip()

        try:
            before_paren, rest = text.split('(', 1)
            custom_name = before_paren.strip()
            ns = rest.split(')', 1)[0].strip()

        except ValueError:
            self.get_logger().error(f"[DeathNode] Hibás üzenet formátum a status topicon: {text}")
            return
        
        self.tank_names[ns] = custom_name

    def on_tank_destroyed(self, msg: String):
        try:
            destroyed_ns, killer_ns = msg.data.split(';',1)
        except ValueError:
            self.get_logger().error(f"[DeathNode] Hibás üzenet formátum: {msg.data}")
            return
        
        if destroyed_ns != self.ns:
            return
        
        killer_name = self.tank_names.get(killer_ns, killer_ns)
        vitcim_name = self.tank_names.get(destroyed_ns, destroyed_ns)

        death_note = f"{killer_name} megölte {vitcim_name}-t ({killer_name} -> {vitcim_name})"
        
        self.get_logger().info('>>>' + death_note + '<<<')
        print('\n' + '=' *60)
        print('💀 MEGSEMMISÜLTÉL 💀')
        print('=' *60)
        print(death_note)
        print('=' *60 + '\n')

        try:
            if self.rviz_proc and self.rviz_proc.poll() is None:
                self.rviz_proc.terminate()
        except Exception:
            pass

        try:
            if self.teleop_proc and self.teleop_proc.poll() is None:
                self.teleop_proc.terminate()
        except Exception:
            pass

            
def control_tank(selected_ns: str, custom_name: str):
    #tank respawn a kezdeti pozícióba
    print(f'[select_tank] Respawning tank: {selected_ns}')
    respawn_tank(selected_ns)


    launch_cmd = ["ros2", "launch", "wot", "user_client.launch.py",
           f"robot_name:={selected_ns}",
           f'custom_name:="{custom_name}"']
    
    teleop_cmd = ["ros2", "run", "wot", "tank_teleop",
            "--ros-args", 
            "--remap", f"/cmd_vel:={selected_ns}/cmd_vel",
            "--remap", f"/fire:={selected_ns}/fire"]
    
    print(f"[select_tank] Indítom a launch-ot: {launch_cmd}")
    rviz_proc = subprocess.Popen(launch_cmd)

    print(f"[select_tank] Indítom a teleopot: {teleop_cmd}")
    teleop_proc = subprocess.Popen(teleop_cmd)

    return rviz_proc, teleop_proc

class ClaimTankClient(Node):
    def __init__(self):
        super().__init__('claim_tank_client')
        self.cli = self.create_client(Claimtank, 'claim_tank')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Szolgáltatás nem elérhető, várok...')

    def claim_tank(self, tank_ns: str, user: str) -> bool:
            req = Claimtank.Request()
            req.tank_ns = tank_ns
            req.user = user
            req.release = False

            future = self.cli.call_async(req)
            rclpy.spin_until_future_complete(self, future)
            response =future.result()
            print(response.message)
            return response.success
    def release_tank(self, tank_ns: str, user: str) -> bool:
            request = Claimtank.Request()
            request.tank_ns = tank_ns
            request.user = user
            request.release = True

            future = self.cli.call_async(request)
            rclpy.spin_until_future_complete(self, future)
            response =future.result()
            print(response.message)
            

def main(args=None):
    #annyi tankot inditunk el, amennyi a multi_robotban van
    tanks = [f"tank{i}" for i in range(1, 21)]

    print("válaszd ki melyik tankot szeretnéd vezérelni:")
    for i, t in enumerate(tanks,start=1):
        print(f"{i}: {t}")

    while True:
        try:
            choice = int(input("Add meg a számot (pl. 1): "))
            if 1 <= choice <= len(tanks):
                break
            else:
                print("Nem megfelelő szám, válassz újat.")
        except ValueError:
            print("Nem megfelelő bemenet, próbáld újra.")
        
    selected_ns = tanks[choice - 1]

    custom_name=input(f"Adj nevet a tankodnak(Nyomj Entert az alapértelmezett névhez: {selected_ns}): ").strip()
    if not custom_name:
        custom_name = selected_ns

    print(f"\n>> Választott tank: {selected_ns} a választott név: {custom_name} <<\n")
   
    rclpy.init()
    
    claim_node = ClaimTankClient()
    ok = claim_node.claim_tank(selected_ns, custom_name)
    if not ok:
        print(f"[select_tank] Nem sikerült lefoglalni a tankot: {selected_ns}. Kilépés.")
        claim_node.destroy_node()
        rclpy.shutdown()
        return
    
    rviz_proc, teleop_proc = control_tank(selected_ns, custom_name)


    node = DeathNode(selected_ns, custom_name, rviz_proc, teleop_proc)
    try: 
        rclpy.spin(node)
    except KeyboardInterrupt:
        print ("\n[select_tank] Kilépés(Ctrl+C)...")
    finally:
        try:
            if rviz_proc and rviz_proc.poll() is None:
                rviz_proc.terminate()
            
        except Exception:
            pass
        try:
            if teleop_proc and teleop_proc.poll() is None:
                teleop_proc.terminate()
        except Exception:
            pass

        try:
            claim_node.release_tank(selected_ns, custom_name)
        except Exception as e:
            print(f"[select_tank] Hiba a tank felszabadításakor: {e}")

        claim_node.destroy_node()
        node.destroy_node()

        print(f'\n[select_tank] Despawning tank: {selected_ns}')
        try:
            despawn_tank(selected_ns)
        except Exception as e:
            print(f"[select_tank] Hiba a tank despawnolásakor: {e}")

        if rclpy.ok():
            rclpy.shutdown()
if __name__ == '__main__':
    main()