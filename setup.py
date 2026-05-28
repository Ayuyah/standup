from setuptools import setup

setup(
    name="standup",
    version="1.0.0",
    py_modules=["standup"],
    entry_points={
        "console_scripts": [
            "standup=standup:main",
        ],
    },
)
