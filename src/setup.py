from setuptools import setup, find_packages

setup(name='tyefi',
    version='0.0.1',
    description='tyefi DSP toolkit',
    long_description='Components, tools, and utilities to configure tyefi DSP boards and program them from SigmaStudio', 
    url='https://github.com/tye-begotten/hifiberry-dsp',
    author='Tye Jones',
    author_email='tye@begottenmedia.com',
    license='None',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Topic :: System :: Hardware :: Hardware Drivers',
        'Programming Language :: Python :: 3.11'
    ],
    packages=find_packages(),
    install_requires=[
        'xmltodict',
        'spidev', 
        'pyalsaaudio', 
        'requests',
        'RPi.GPIO'
    ],
    scripts=[
        'bin/dsptoolkit',
        'bin/sigmatcpserver',
        'bin/mergeparameters',
        'bin/optimizer-client',
        'bin/spdifclockgen'
    ],
    
    keywords='audio raspberrypi dsp',
      zip_safe=False)
