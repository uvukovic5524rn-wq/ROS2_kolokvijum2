import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from example_interfaces.action import Fibonacci


class FibonacciServer(Node):

    def __init__(self):
        super().__init__('fibonacci_server')

        self.server = ActionServer(
            self,
            Fibonacci,
            'fib',
            self.execute_callback
        )

    def execute_callback(self, goal_handle):
        order = goal_handle.request.order
        result = Fibonacci.Result()

        if order < 2 or order > 47:
            goal_handle.abort()
            return result

        sequence = [0, 1]

        for i in range(2, order):
            sequence.append(sequence[-1] + sequence[-2])

            feedback = Fibonacci.Feedback()
            feedback.sequence = sequence
            goal_handle.publish_feedback(feedback)

            time.sleep(0.5)

        goal_handle.succeed()
        result.sequence = sequence

        return result


def main():
    rclpy.init()
    node = FibonacciServer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
