# TG200 ROS2 Robotics Application

## 1. Project Overview

The TG200 ROS2 Robotics Application is a modular robotics software project developed using ROS 2. It integrates a simulated TwoGrip TG200 gripper, IODD-based device configuration, MQTT communication, vision-based object detection, and pick-and-place orchestration.

## 2. Technology Stack

- ROS 2 Lyrical
- Ubuntu 26.04
- Python 3
- Docker and Docker Compose
- MQTT / Mosquitto
- TF2
- MoveIt 2 integration components

## 3. Project Structure

```text
TG200-ROS2-Robotics-Application/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── PUSH_HISTORY.txt
└── ros2_ws/
    └── src/
        ├── tg200_interfaces/
        ├── tg200_gripper/
        ├── tg200_vision/
        └── tg200_orchestrator/
```

## 4. Main Components

### TG200 Interfaces
- Custom Detection message
- DetectionArray message
- PickPlace action

### TG200 Gripper
- IODD XML parser
- Gripper simulator
- Process-data handling
- MQTT communication
- Gripper status and command handling

### Vision Module
- Simulated object detection
- Object pose generation
- Publishes detections on `/vision/detections`

### Pick-and-Place Orchestrator
- Pose validation
- Gripper controller
- Grasp validation
- Recovery management
- Pick-and-place sequence

## 5. Prerequisites

- Docker Desktop
- Git
- Windows 10/11 or Linux

## 6. Installation and Execution

Clone the repository:

```bash
git clone https://github.com/kadamanushka/TG200-ROS2-Robotics-Application.git
cd TG200-ROS2-Robotics-Application
```

Build and start the application:

```bash
docker compose up --build
```

Stop the application:

```bash
docker compose down
```

## 7. ROS 2 Workspace Build

Inside the running ROS 2 container:

```bash
source /opt/ros/lyrical/setup.bash
cd /workspace/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## 8. Verification Commands

```bash
ros2 topic list
ros2 action list
ros2 topic echo /vision/detections
ros2 topic echo /tg200/gripper/status
```

## 9. Expected Output

- ROS 2 nodes initialize successfully.
- Vision publisher periodically publishes simulated object detections.
- TG200 gripper simulator processes open and close commands.
- MQTT communication supports gripper process-data exchange.
- Pick-and-place orchestration components provide the application workflow.

## 10. Project History

Refer to `PUSH_HISTORY.txt` for the development and Git push history.

## 11. Limitations

The project uses simulated gripper and vision components. Real robot operation requires appropriate hardware drivers, robot configuration, and safety validation.

---

Developed as part of the TG200 Robotics Application assignment.
