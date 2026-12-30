import math
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse
from custom_action_interfaces.action import DriveDistance


class Voznja(Node):

    def __init__(self):
        super().__init__('voznja')

        self.declare_parameter('obstacle_m', 2.0)

        self.server = ActionServer(
            self,
            DriveDistance,
            'vozi',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback
        )

        self.get_logger().info('Server vozi je pokrenut.')

    def goal_callback(self, goal):
        d = goal.distance_m
        v = goal.speed_mps

        if not math.isfinite(d) or not math.isfinite(v):
            return GoalResponse.REJECT

        if not (0.0 < d <= 10.0 and 0.0 < v <= 0.5):
            return GoalResponse.REJECT

        return GoalResponse.ACCEPT

    def execute_callback(self, goal_handle):
        distance = goal_handle.request.distance_m
        speed = goal_handle.request.speed_mps

        obstacle = self.get_parameter('obstacle_m').value

        safety_distance = 0.2
        limit = max(0.0, obstacle - safety_distance)

        target = min(distance, limit)

        traveled = 0.0
        dt = 0.1
        step = speed * dt

        feedback = DriveDistance.Feedback()
        result = DriveDistance.Result()

        while traveled < target:
            time.sleep(dt)

            if target - traveled <= step + 1e-9:
                traveled = target
            else:
                traveled += step

            feedback.traveled_m = traveled
            feedback.progress_pct = traveled / distance * 100.0

            goal_handle.publish_feedback(feedback)

        result.traveled_m = traveled

        if target == distance:
            result.reason = 'cilj'
            goal_handle.succeed()
        else:
            result.reason = 'prepreka'
            goal_handle.abort()

        return result


def main(args=None):
    rclpy.init(args=args)
    node = Voznja()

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
