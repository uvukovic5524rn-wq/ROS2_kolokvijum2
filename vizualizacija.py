import sys
import rclpy

from rclpy.action import ActionClient
from custom_action_interfaces.action import DriveDistance
from rcl_interfaces.srv import GetParameters

from python_qt_binding.QtCore import QTimer
from python_qt_binding.QtGui import QColor, QPen, QBrush
from python_qt_binding.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QDoubleSpinBox, QPushButton, QProgressBar,
    QGraphicsScene, QGraphicsView
)


class Vizualizacija(QWidget):

    def __init__(self, node):
        super().__init__()

        self.node = node
        self.client = ActionClient(node, DriveDistance, 'vozi')
        self.param_client = node.create_client(
            GetParameters, '/voznja/get_parameters'
        )

        self.distance = 3.0
        self.obstacle = 2.0
        self.traveled = 0.0

        self.setWindowTitle('ROS2 - Simulacija robota')
        self.resize(800, 400)

        layout = QVBoxLayout(self)
        controls = QHBoxLayout()

        self.distance_input = QDoubleSpinBox()
        self.distance_input.setRange(0.0, 10.0)
        self.distance_input.setValue(3.0)
        self.distance_input.setSingleStep(0.1)

        self.speed_input = QDoubleSpinBox()
        self.speed_input.setRange(0.0, 0.5)
        self.speed_input.setValue(0.5)
        self.speed_input.setSingleStep(0.05)

        self.button = QPushButton('Pokreni robota')
        self.button.clicked.connect(self.start)

        controls.addWidget(QLabel('Rastojanje (m):'))
        controls.addWidget(self.distance_input)
        controls.addWidget(QLabel('Brzina (m/s):'))
        controls.addWidget(self.speed_input)
        controls.addWidget(self.button)

        layout.addLayout(controls)

        self.details = QLabel()
        self.details.setWordWrap(True)
        layout.addWidget(self.details)

        self.scene = QGraphicsScene(0, 0, 720, 200)
        self.view = QGraphicsView(self.scene)
        self.view.setMinimumHeight(220)
        layout.addWidget(self.view)

        self.info = QLabel('Pređeno rastojanje: 0.000 m')
        self.progress = QProgressBar()
        self.status = QLabel('Spreman za pokretanje')

        layout.addWidget(self.info)
        layout.addWidget(self.progress)
        layout.addWidget(self.status)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.spin_ros)
        self.timer.start(30)

        self.draw()

    def spin_ros(self):
        rclpy.spin_once(self.node, timeout_sec=0.0)

    def draw(self):
        self.scene.clear()

        granica = max(0.0, self.obstacle - 0.2)

        self.details.setText(
            f'Položaj prepreke od starta: {self.obstacle:.2f} m | '
            f'Zadato rastojanje do cilja: {self.distance:.2f} m\n'
            f'Bezbednosno odstojanje: 0.20 m | '
            f'Granica zaustavljanja: {granica:.2f} m\n'
            'Crveno: prepreka | Žuto: bezbednosna zona | '
            'Zeleno: cilj | Plavo: robot'
        )

        maximum = max(4.0, self.distance, self.obstacle + 0.5)
        scale = 620.0 / maximum

        def position(value):
            return 45 + value * scale

        self.scene.addRect(
            30, 65, 660, 65,
            QPen(QColor('#64748b')),
            QBrush(QColor('#e2e8f0'))
        )

        safety_start = position(max(0.0, self.obstacle - 0.2))
        obstacle_x = position(self.obstacle)

        self.scene.addRect(
            safety_start, 65, obstacle_x - safety_start, 65,
            QPen(QColor('#facc15')),
            QBrush(QColor('#fde68a'))
        )

        self.scene.addRect(
            obstacle_x, 65, 8, 65,
            QPen(QColor('#dc2626')),
            QBrush(QColor('#dc2626'))
        )

        obstacle_label = self.scene.addSimpleText(
            f'Prepreka: {self.obstacle:.2f} m'
        )
        obstacle_label.setPos(obstacle_x - 45, 10)

        goal_x = position(self.distance)

        self.scene.addLine(
            goal_x, 45, goal_x, 145,
            QPen(QColor('#16a34a'), 3)
        )

        goal_label = self.scene.addSimpleText(
            f'Cilj: {self.distance:.2f} m'
        )
        goal_label.setPos(goal_x - 30, 35)

        robot_x = position(self.traveled)

        for wheel_y in (75, 113):
            self.scene.addRect(
                robot_x - 12, wheel_y, 24, 9,
                QPen(QColor('#1e293b')),
                QBrush(QColor('#1e293b'))
            )

        self.scene.addRect(
            robot_x - 15, 84, 30, 29,
            QPen(QColor('#1d4ed8')),
            QBrush(QColor('#3b82f6'))
        )

        self.scene.addEllipse(
            robot_x + 3, 94, 7, 7,
            QPen(QColor('white')),
            QBrush(QColor('white'))
        )

        for i in range(int(maximum) + 1):
            x = position(i)

            self.scene.addLine(x, 130, x, 140)

            label = self.scene.addSimpleText(f'{i} m')
            label.setPos(x - 8, 145)

    def start(self):
        if not self.client.server_is_ready():
            self.status.setText('Server vozi nije pokrenut!')
            return

        if not self.param_client.service_is_ready():
            self.status.setText('Parametri servera nisu dostupni.')
            return

        self.distance = self.distance_input.value()
        self.traveled = 0.0

        self.progress.setValue(0)
        self.button.setEnabled(False)
        self.status.setText('Priprema akcije...')

        request = GetParameters.Request()
        request.names = ['obstacle_m']

        future = self.param_client.call_async(request)
        future.add_done_callback(self.send_goal)

    def send_goal(self, future):
        try:
            self.obstacle = future.result().values[0].double_value
        except Exception:
            self.status.setText('Greska pri citanju prepreke.')
            self.button.setEnabled(True)
            return

        self.draw()
        self.info.setText('Pređeno rastojanje: 0.000 m')

        goal = DriveDistance.Goal()
        goal.distance_m = self.distance
        goal.speed_mps = self.speed_input.value()

        future = self.client.send_goal_async(
            goal, feedback_callback=self.feedback_callback
        )

        future.add_done_callback(self.goal_response)

    def goal_response(self, future):
        handle = future.result()

        if not handle.accepted:
            self.status.setText('REJECTED - zahtev je odbijen')
            self.button.setEnabled(True)
            return

        self.status.setText('Robot se kreće...')

        future = handle.get_result_async()
        future.add_done_callback(self.result_callback)

    def feedback_callback(self, msg):
        feedback = msg.feedback

        self.traveled = feedback.traveled_m
        self.progress.setValue(round(feedback.progress_pct))

        self.info.setText(
            f'Pređeno rastojanje: {self.traveled:.3f} m | '
            f'Napredak: {feedback.progress_pct:.1f}%'
        )

        self.draw()

    def result_callback(self, future):
        response = future.result()
        result = response.result

        self.traveled = result.traveled_m
        self.draw()

        if self.distance > 0:
            self.progress.setValue(
                round(self.traveled / self.distance * 100)
            )

        if response.status == 4:
            self.status.setText('SUCCEEDED - Cilj dostignut')
        elif response.status == 6:
            self.status.setText('ABORTED - Dostignuta granica bezbednog kretanja')
        else:
            self.status.setText(f'Status: {response.status}')

        self.info.setText(
            f'Pređeno rastojanje: {result.traveled_m:.3f} m | '
            f'Razlog: {result.reason}'
        )

        self.button.setEnabled(True)


def main():
    rclpy.init()
    node = rclpy.create_node('vizualizacija')

    app = QApplication(sys.argv)
    window = Vizualizacija(node)

    window.show()
    app.exec_()

    window.timer.stop()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
