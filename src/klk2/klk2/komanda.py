import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from custom_action_interfaces.action import DriveDistance


class Komanda(Node):

    def __init__(self):
        super().__init__('komanda')
        self.client = ActionClient(self, DriveDistance, 'vozi')

    def feedback_callback(self, msg):
        feedback = msg.feedback

        print(
            f'Predjeno: {feedback.traveled_m:.3f} m | '
            f'Napredak: {feedback.progress_pct:.1f}%'
        )

    def send_goal(self, distance, speed):
        goal = DriveDistance.Goal()
        goal.distance_m = distance
        goal.speed_mps = speed

        self.client.wait_for_server()

        future = self.client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )

        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()

        if not goal_handle.accepted:
            print('Zahtev je odbijen.')
            return

        print('Zahtev je prihvacen.')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        response = result_future.result()

        print(f'Predjeno: {response.result.traveled_m:.3f} m')
        print(f'Razlog: {response.result.reason}')
        print(f'Status: {response.status}')


def main(args=None):
    rclpy.init(args=args)
    node = Komanda()

    try:
        distance = float(input('Unesi rastojanje (m): '))
        speed = float(input('Unesi brzinu (m/s): '))

        node.send_goal(distance, speed)

    except ValueError:
        print('Neispravan unos.')

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
