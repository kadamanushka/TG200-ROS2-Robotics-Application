from setuptools import find_packages, setup

package_name = 'tg200_gripper'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'paho-mqtt',
    ],
    zip_safe=True,
    maintainer='TG200 Robotics Team',
    maintainer_email='team@example.com',
    description='TG200 gripper simulation and IODD MQTT bridge',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'gripper_iodd = tg200_gripper.gripper_iodd_node:main',
        ],
    },
)
