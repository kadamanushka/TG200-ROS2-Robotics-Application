FROM tg200-ros2:dev

SHELL ["/bin/bash", "-c"]

WORKDIR /workspace

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    mosquitto \
    mosquitto-clients \
    python3-paho-mqtt \
    && rm -rf /var/lib/apt/lists/*

COPY ros2_ws/src /workspace/ros2_ws/src
COPY iodd /workspace/iodd

RUN source /opt/ros/lyrical/setup.bash && \
    cd /workspace/ros2_ws && \
    colcon build --symlink-install

CMD ["bash", "-lc", "source /opt/ros/lyrical/setup.bash && source /workspace/ros2_ws/install/setup.bash && mosquitto -d && exec ros2 launch tg200_orchestrator system.launch.py"]
