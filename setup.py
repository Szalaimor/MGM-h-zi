from setuptools import find_packages, setup
from glob import glob

package_name = 'wot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', [
            'launch/user_client.launch.py',
            'launch/multi_robot.launch.py',
            'launch/launch.xml',
            'launch/robot.xml',
        ]),
        ('share/' + package_name + '/rviz', glob('rviz/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='szalai',
    maintainer_email='szalai@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'name_space_node = wot.namespace_node:main',
            'select_tank = wot.select_tank:main',
            'tank_teleop = wot.tank_teleop:main',
            'tank_de_and_respawner = wot.tank_de_and_respawner:main',
            'shooting_node = wot.shooting_node:main',
            'claim_tank_server = wot.claim_tank_server:main',
            'score_node = wot.scorenode:main',
        ],
    },
)
