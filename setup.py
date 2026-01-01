from setuptools import setup, find_packages

setup(
    name="bank-transaction-risk",
    version="0.1.0",
    description="Console-based banking transaction risk and anomaly analyzer",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",

    author="Hossam Elsherbiny",

    package_dir={"": "src"},
    packages=find_packages(where="src"),

    install_requires=[
        "pandas",
        "numpy",
        "scipy"
    ],

    entry_points={
        "console_scripts": [
            "bank-risk-analyzer=bank_transaction_risk.app.console_app:main"
        ]
    },
)
