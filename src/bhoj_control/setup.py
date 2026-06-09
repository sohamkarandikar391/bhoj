from setuptools import find_packages, setup

package_name = 'bhoj_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='soham',
    maintainer_email='skarand4@asu.edu',
    description='Runtime nodes for the Bhoj 5-DOF arm: IK service, hardware bringup, motion utilities.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'ik_service_node = bhoj_control.ik_service_node:main',
            'hardware_bridge = bhoj_control.hardware_bridge:main',
            'pick_and_place = bhoj_control.pick_and_place:main'
        ],
    },
)
