from setuptools import setup, find_packages

setup(
    name="aicli-hub",
    version="1.0.0",
    description="Universal AI CLI Hub - manage & run all AI coding agents",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="George Pricop",
    author_email="",
    url="https://github.com/Gzeu/aicli-hub",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.1",
        "rich>=13.0",
    ],
    entry_points={
        "console_scripts": [
            "aicli=aicli_hub.cli:main",
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Environment :: Console",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
    ],
)
