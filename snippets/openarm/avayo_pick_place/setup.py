from setuptools import find_packages, setup

setup(
    name='avayo_pick_place',
    version='0.1.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/avayo_pick_place']),
        ('share/avayo_pick_place', ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Hussain Ahmad',
    maintainer_email='todo@example.com',
    description='Pick-and-place demo for the AVAYO robot (OpenArm 2.0)',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'pick_place = avayo_pick_place.pick_place_node:main',
    ]},
)
