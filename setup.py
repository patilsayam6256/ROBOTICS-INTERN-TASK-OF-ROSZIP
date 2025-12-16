#!/usr/bin/env python

from setuptools import setup, find_packages

setup(
    name='correct_pick_and_place',
    version='0.1.0',
    packages=find_packages(),
    install_requires=['rospy', 'std_msgs', 'geometry_msgs'],
    author='Robot Developer',
    description='Pick and place using ROS',
    license='BSD'
)
