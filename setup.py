from setuptools import setup, find_packages

setup(
    name='TestHarness',
    version='0.1.0',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'TestHarness = testharness.__main__:main',
        ],
    },
    install_requires=[
        'wmi',
        'pywin32',
    ],
    author='Jack McDowell',
    description='A test harness that runs a series of test steps across a set of VMs.',
    license="MIT",
    long_description=open('README.md', encoding='utf-8').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/Jack-McDowell/TestHarness',
    classifiers=[
        'Programming Language :: Python :: 3',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)