import pandas as pd
from pathlib import Path

class TransactionFlagger:
    """
    Extracts and manages suspicious transactions based on fraud indicators.
    """

    def __init__(self, df: pd.DataFrame):
        """
        Initialize with a cleaned transaction DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            Cleaned transaction dataset.
        """
        self.df = df.copy()


    def extract_flagged_transactions(self) -> pd.DataFrame:
        """
        Returns all transactions where:
        - isFraud == 1 OR
        - isFlaggedFraud == 1
        """
        flagged_df = self.df[
            (self.df["isFraud"] == 1) |
            (self.df["isFlaggedFraud"] == 1)
        ]

        self.df = flagged_df
        return self.df


    def save_flagged_transactions(self, output_path: str | None = None) -> None:
        """
        Save the flagged transactions dataset.

        This method persists the risk score DataFrame produced by the
        RiskScorer to the specified file path. The output format
        is inferred from the file extension.

        Parameters
        ----------
        output_path : str
            Destination path for the cleaned dataset (e.g.,
            'reports/flagged_transactions.csv').

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If the DataFrame is empty or the file format is unsupported.
        """
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent.parent / "reports" / "flagged_transactions.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path = str(output_path)

        if self.df.empty:
            raise ValueError("Cannot save an empty DataFrame.")

        if output_path.endswith(".csv"):
            self.df.to_csv(output_path, index=False)
        else:
            raise ValueError("Unsupported file format. Use .csv")