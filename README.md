# ROS2 - drugi kolokvijum

## Pokretanje Ubuntu-a

Pokrenuti UTM i XQuartz.

```bash
ssh -X una@192.168.64.3
```

## Build

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

U svakom novom terminalu:

```bash
source ~/ros2_ws/install/setup.bash
```

## Test node

```bash
ros2 run klk2 test_node
```

## Fibonacci demo

Terminal 1:

```bash
python3 ~/ros2_ws/fib_demo_local.py
```

Terminal 2:

```bash
ros2 action send_goal /fib example_interfaces/action/Fibonacci "{order: 6}" --feedback
```

Zaustaviti demo server pre pokretanja sopstvenog servera.

## Fibonacci server i klijent

Terminal 1:

```bash
ros2 run klk2 server
```

Terminal 2:

```bash
ros2 run klk2 klijent
```

## Voznja robota

Terminal 1:

```bash
ros2 run klk2 voznja
```

Terminal 2:

```bash
ros2 run klk2 komanda
```

Testovi (rastojanje, brzina):

- 1.0, 0.25
- 1.8, 0.5
- 3.0, 0.5
- 1.0, 0
- 1.03, 0.5

## Promena polozaja prepreke

```bash
ros2 param get /voznja obstacle_m
ros2 param set /voznja obstacle_m 3.5
ros2 param set /voznja obstacle_m 2.0
```

## Graficka vizualizacija

Terminal 1:

```bash
ros2 run klk2 voznja
```

Terminal 2 (SSH sa -X):

```bash
python3 ~/ros2_ws/vizualizacija.py
```

## RQT Graph

```bash
ros2 run rqt_graph rqt_graph
```

Zaustavljanje programa: Ctrl + C
