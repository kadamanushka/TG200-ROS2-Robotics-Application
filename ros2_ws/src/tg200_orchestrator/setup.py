
from setuptools import find_packages, setup

package_name = 'tg200_orchestrator'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        ('share/' + package_name, ['package.xml']),
        (
            'share/' + package_name + '/launch',
            ['launch/system.launch.py']
        ),
    ],
    install_requires=['setuptools'],
    extras_require={'test': ['pytest']},
    zip_safe=True,
    maintainer='TG200 Robotics Team',
    maintainer_email='team@example.com',
    description='TG200 pick and place orchestrator',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'pick_place_node = tg200_orchestrator.pick_place_node:main',
        ],
    },
)
