import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from custom_action_interfaces.action import Fibonacci as F


class FibonacciServer(Node):

    def __init__(self):
        super().__init__('fibonacci_server')
        self.server = ActionServer(
            self, F, 'fib', self.execute_callback
        )

    def execute_callback(self, goal_handle):
        n = goal_handle.request.order
        result = F.Result()

        if n < 2 or n > 47:
            goal_handle.abort()
            return result

        sequence = [0, 1]

        for i in range(2, n):
            sequence.append(sequence[-1] + sequence[-2])

            feedback = F.Feedback()
            feedback.sequence = sequence
            goal_handle.publish_feedback(feedback)

            time.sleep(0.5)

        goal_handle.succeed()
        result.sequence = sequence
        return result


def main(args=None):
    rclpy.init(args=args)
    node = FibonacciServer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.server.destroy()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
