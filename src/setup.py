from setuptools import setup, find_packages

setup(name='tyefi',
    version='0.0.1',
    description='tyefi car stereo-like thing',
    long_description='Components, tools, and utilities to configure tyefi DSP boards and program them from SigmaStudio', 
    url='https://github.com/tye-begotten/tyefi',
    author='Tye Jones',
    author_email='tye@begottenmedia.com',
    package_dir={'': '.'},
    license='None',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Topic :: System :: Hardware :: Hardware Drivers',
        'Programming Language :: Python :: 3.11'
    ],
    packages=find_packages(),
    install_requires=[
        'gpiozero',
        'xmltodict',
        # 'spidev', 
        # 'pyalsaaudio', 
        'requests',
        'click',
        # 'beget',
        'ty3',
        'ty3_pi',
        # 'python3-xlib',
        'dotenv',
        # 'python-mpd2',
        'imutils',
        # 'piolib',
        # 'python-socketio',
        # 'python-socketio-client',
        # 'zope-event',
        # 'eventlet',
        # 'xpywm',
        # 'async-tkinter-loop',
        'ttkthemes',
        # 'aiotkinter',
        # 'rpi_ws281x',
        # 'sqlite3',
        # 'opencv-python',
        # 'musicpd', # packaged used by moOde
    ],
    scripts=[
        'bin/selfboot',
        'bin/tyefi',
    ],
    
    keywords='audio raspberrypi dsp',
    zip_safe=False
)