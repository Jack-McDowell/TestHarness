from setuptools import setup, find_packages

setup(
    name='TestHarness',
    version='0.1.0',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'testharness = testharness.__main__:main',
        ],
    },
    install_requires=[],
    author='Jack McDowell',
    description='A test harness that runs a series of test steps across a set of VMs.',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/Jack-McDowell/TestHarness',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)