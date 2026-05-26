from setuptools import find_packages
from setuptools import setup

setup(
    name='covision_drone_spot_micro',
    version='0.1.0',
    packages=find_packages(
        include=('covision_drone_spot_micro', 'covision_drone_spot_micro.*')),
)
