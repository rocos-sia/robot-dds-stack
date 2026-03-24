# __init__.py
from .robot import Robot, default_robot
from .arm import Arm

__version__ = "0.1.0"
__author__ = "SJC"

__all__ = ['Robot', 'Arm', 'default_robot']