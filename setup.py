from setuptools import setup, find_packages, find_namespace_packages

setup(name='tyefi',
version='0.1',
description='tyefi car stereo',
url='https://begottenmedia.com',
author='tye',
author_email='tye@begottenmedia.com',
license='MIT',
package_dir={"":"src"},
packages=find_packages(),
# packages=['pi'],
install_requires=[
        'beget',
        'beget_pi',
        'protobuf<=3.19.0',
        'gpiozero',
    ],
zip_safe=False)