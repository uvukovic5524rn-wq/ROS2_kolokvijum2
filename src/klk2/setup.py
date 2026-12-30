from setuptools import find_packages, setup

package_name = 'klk2'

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
    maintainer='una',
    maintainer_email='una@todo.todo',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'voznja = klk2.voznja:main',
            'komanda = klk2.komanda:main',
            'server = klk2.server:main',
            'klijent = klk2.klijent:main',
            'test_node = klk2.my_first_node:main',
        ],
    },
)
