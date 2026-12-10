from setuptools import setup, find_packages


setup(
    name="FreiPose_Recorder",
    version='1.0.0',
    description='Tool to record videos using (multiple) Basler Cameras synchornoiusly',
    url='https://github.com/Optophys-Lab/FreiPose_Recorder',
    author='Artur',
    python_requires=">=3.8,<3.11",
    packages=find_packages(exclude=["circuitpython.*", "circuitpython"]),
    install_requires=["numpy",
                      "pyqt6 == 6.4.2",
                      "pyqt6-qt6 == 6.4.2",  # must match pyqt6, else QtCore DLL load fails
                      "pyqtgraph",
                      "pypylon == 3.0.1",
                      "vidgear[core]",
                      "setuptools < 81",  # vidgear needs pkg_resources (removed in setuptools 81)
                      "pyserial",
                      "opencv-python"]
)
