import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from custom_action_interfaces.action import Fibonacci as F


class FibonacciClient(Node):

    def __init__(self):
        super().__init__('fibonacci_client')
        self.client = ActionClient(self, F, 'fib')

    def feedback_callback(self, feedback_msg):
        print('Feedback:', feedback_msg.feedback.sequence)

    def send_goal(self, order):
        goal = F.Goal()
        goal.order = order

        self.client.wait_for_server()

        future = self.client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )

        rclpy.spin_until_future_complete(self, future)
        goal_handle = future.result()

        if not goal_handle.accepted:
            print('Goal rejected')
            return

        print('Goal accepted')

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        response = result_future.result()

        print('Result:', response.result.sequence)
        print('Status:', response.status)


def main(args=None):
    rclpy.init(args=args)
    node = FibonacciClient()
    node.send_goal(6)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
