import pandas as pd
from pathlib import Path
from scipy.stats import zscore


class RiskScorer:
    """
    Computes customer risk scores using statistical anomaly detection.
    """
    feature_columns = ["transaction_count", 
                       "total_amount",
                       "avg_amount",
                       "max_amount",
                       "avg_daily_txn_velocity",
                       "rolling_mean_amount",
                       "rolling_sum_amount",
                       "rolling_std_amount"
                       ]

    def __init__(self, df: pd.DataFrame, zscore_thresholds: dict | None = None):
        """
        Parameters
        ----------
        df : pd.DataFrame
            Customer-level feature dataframe
        zscore_thresholds : dict, optional
            Custom thresholds for risk band classification
        """

        self.df = df.copy()

        self.thresholds = zscore_thresholds or {
            "low": 1.0,
            "medium": 2.0,
            "high": 3.0
        }


    def compute_z_scores(self) -> pd.DataFrame:
        """
        Compute Z-scores for selected feature columns
        """

        z_df = self.df[self.feature_columns].apply(
            lambda x: zscore(x, nan_policy="omit")
        )

        z_df = z_df.add_prefix("z_")
        return z_df


    def compute_risk_score(self, z_df: pd.DataFrame) -> pd.Series:
        """
        Compute final risk score as mean absolute Z-score
        """

        return z_df.abs().mean(axis=1)


    def classify_risk_band(self, risk_score: float) -> str:
        """
        Convert numeric risk score into risk band
        """

        if risk_score < self.thresholds["low"]:
            return "Low"
        elif risk_score < self.thresholds["medium"]:
            return "Medium"
        elif risk_score < self.thresholds["high"]:
            return "High"
        else:
            return "Critical"


    def score(self) -> pd.DataFrame:
        """
        Run full risk scoring pipeline
        """

        z_df = self.compute_z_scores()
        self.df = pd.concat([self.df, z_df], axis=1)

        self.df["risk_score"] = self.compute_risk_score(z_df)
        self.df["risk_band"] = self.df["risk_score"].apply(self.classify_risk_band)

        return self.df


    def save_risk_score(self, output_path: str | None = None) -> None:
        """
        Save the risk score for customer dataset.

        This method persists the risk score DataFrame produced by the
        RiskScorer to the specified file path. The output format
        is inferred from the file extension.

        Parameters
        ----------
        output_path : str
            Destination path for the cleaned dataset (e.g.,
            'reports/customer_risk_summary.csv').

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If the DataFrame is empty or the file format is unsupported.
        """
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent.parent / "reports" / "customer_risk_summary.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path = str(output_path)

        if self.df.empty:
            raise ValueError("Cannot save an empty DataFrame.")

        if output_path.endswith(".csv"):
            self.df.to_csv(output_path, index=False)
        else:
            raise ValueError("Unsupported file format. Use .csv")