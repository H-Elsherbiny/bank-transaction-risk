import pandas as pd
from pathlib import Path
from datetime import datetime


class ReportGenerator:
    """
    Generates a textual risk report summarizing high-risk customers
    and overall fraud risk findings.
    """

    def __init__(self, df: pd.DataFrame):
        """
        Parameters
        ----------
        df : pd.DataFrame
            Customer-risk summary dataframe
        """
        self.df = df.copy()


    def generate(self, top_n: int = 10, output_path: str | None = None) -> None:
        """
        Generate the risk report.
        
        Parameters
        ----------
        top_n : int, optional, default = 10
            top_n customers in risk
        output_path : str
            Destination path for the cleaned dataset (e.g.,
            'reports/report.txt').

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If the DataFrame is empty or the file format is unsupported.

        """
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent.parent / "reports" / "report.txt"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path = str(output_path)
        
        if not output_path.endswith(".txt"):
            raise ValueError("Unsupported file format. Please use a .txt file extension.")

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        total_customers = len(self.df)
        avg_risk = self.df["risk_score"].mean()

        risk_dist = self.df["risk_band"].value_counts()
        top_customers = self.df.sort_values("risk_score", ascending=False).head(top_n)

        with open(output_path, "w") as f:
            f.write("BANK TRANSACTION RISK REPORT\n")
            f.write("=" * 40 + "\n")
            f.write(f"Generated at: {now}\n\n")

            # Summary
            f.write("1. OVERALL SUMMARY\n")
            f.write("-" * 40 + "\n")
            f.write(f"Total customers analyzed: {total_customers}\n")
            f.write(f"Average risk score: {avg_risk:.2f}\n\n")

            # Risk distribution
            f.write("2. RISK BAND DISTRIBUTION\n")
            f.write("-" * 40 + "\n")
            for band, count in risk_dist.items():
                f.write(f"{band}: {count}\n")
            f.write("\n")

            # Top risky customers
            f.write(f"3. TOP {top_n} RISKY CUSTOMERS\n")
            f.write("-" * 40 + "\n")
            for _, row in top_customers.iterrows():
                f.write(
                    f"Customer ID: {row['nameOrig']} | "
                    f"Risk Score: {row['risk_score']:.2f} | "
                    f"Risk Band: {row['risk_band']} | "
                    f"Transactions: {row.get('transaction_count', 'N/A')} | "
                    f"Max Amount: {row.get('max_amount', 'N/A')}\n"
                )
            f.write("\n")

            # Findings
            f.write("4. KEY FINDINGS\n")
            f.write("-" * 40 + "\n")

            if "Critical" in risk_dist:
                f.write(
                    f"- {risk_dist['Critical']} customers classified as CRITICAL risk.\n"
                )

            if avg_risk > 2:
                f.write(
                    "- Overall average risk score is elevated and requires monitoring.\n"
                )
            else:
                f.write(
                    "- Overall average risk score is within acceptable range.\n"
                )

            f.write(
                "- High-risk customers should be prioritized for manual review.\n"
            )