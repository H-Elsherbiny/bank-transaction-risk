import pandas as pd
from pathlib import Path


class FeaturesBuilder:
    """
    Feature engineering utilities for transaction-based fraud detection.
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

    def transaction_count_per_customer(self) -> pd.DataFrame:
        """
        Compute transaction count per customer.

        Returns
        -------
        pd.DataFrame
            Dataset with transaction count per customer.
        """
        df = self.df.groupby("nameOrig").size().rename("transaction_count").reset_index()
        return df
    

    def transaction_amount_stats(self) -> pd.DataFrame:
        """
        Compute total, average, and maximum transaction amounts per customer.
        
        Returns
        -------
        pd.DataFrame
            Dataset with transaction stats per customer.
        """
        df = self.df.groupby("nameOrig")["amount"].agg(total_amount="sum", avg_amount="mean", max_amount="max").reset_index()
        return df


    def daily_transaction_velocity(self) -> None:
        """
        Compute daily transaction velocity per customer.

        Returns
        -------
        pd.DataFrame
            Dataset with daily transaction velocity per customer.
        """
        df = self.df.groupby(["nameOrig", pd.to_datetime(self.df["timestamp"]).dt.date]).size().rename("daily_txn_count").reset_index()
        df.groupby("nameOrig")["daily_txn_count"].mean().rename("avg_daily_txn_velocity").reset_index()
        return df
    

    def rolling_statistics(self, window: str = "24h") -> None:

        # Sort chronologically
        self.df.sort_values(["nameOrig", "timestamp"], inplace=True)

        # Ensure clean index
        self.df.reset_index(drop=True, inplace=True)

        rolling = (
            self.df
            .groupby("nameOrig")
            .rolling(window=window, on="timestamp")["amount"]
        )

        # Compute all rolling features at once
        rolling_features = rolling.agg(
            rolling_mean_amount="mean",
            rolling_sum_amount="sum",
            rolling_tx_count="count"
        )

        # Drop group level index, keep row alignment
        rolling_features = rolling_features.reset_index(level=0, drop=True)

        # Safe join (NO reindexing)
        self.df = self.df.join(rolling_features)


    def rolling_statistics(self, rolling_window: int = 24) -> pd.DataFrame:
        """
        Compute rolling transaction statistics per customer.

        Parameters
        ----------
        rolling_window : int, optional
            Rolling window size (default is 24).

        Returns
        -------
        pd.DataFrame
            Dataset with last rolling statistics per customer.
        """
        rolling_df = self.df.copy()

        rolling_df["rolling_mean_amount"] = (
            rolling_df
            .groupby("nameOrig")["amount"]
            .rolling(rolling_window, min_periods=1)
            .mean()
            .reset_index(level=0, drop=True)
        )

        rolling_df["rolling_sum_amount"] = (
            rolling_df
            .groupby("nameOrig")["amount"]
            .rolling(rolling_window, min_periods=1)
            .sum()
            .reset_index(level=0, drop=True)
        )

        rolling_df["rolling_std_amount"] = (
            rolling_df
            .groupby("nameOrig")["amount"]
            .rolling(rolling_window, min_periods=1)
            .std()
            .reset_index(level=0, drop=True)
        )

        return (rolling_df.groupby("nameOrig").tail(1)[
                ["nameOrig", "rolling_mean_amount", "rolling_sum_amount", "rolling_std_amount"]].reset_index(drop=True))


    def engineer(self, inplace: bool = True) -> pd.DataFrame | None:
        """
        Run the full feature engineering pipeline.

        Parameters
        ----------
        inplace : bool, optional
            save the result dataframe in the same place (default is True).

        Returns
        -------
        pd.DataFrame
            Dataset with engineered features.
        """
        df_features = (
            self.transaction_count_per_customer()
            .merge(self.transaction_amount_stats(), on="nameOrig")
            .merge(self.daily_transaction_velocity(), on="nameOrig")
            .merge(self.rolling_statistics(), on="nameOrig")
        )
        if inplace:
            self.df = df_features
            return None
        return df_features


    def save_featured_data(self, output_path: str | None = None) -> None:
        """
        Save the cleaned transaction dataset to disk.

        This method persists the cleaned DataFrame produced by the
        TransactionCleaner to the specified file path. The output format
        is inferred from the file extension.

        Parameters
        ----------
        output_path : str
            Destination path for the cleaned dataset (e.g.,
            'data/processed/features.csv').

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If the DataFrame is empty or the file format is unsupported.
        """
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent.parent / "data" / "processed" / "features.csv"
            output_path = str(output_path)

        if self.df.empty:
            raise ValueError("Cannot save an empty DataFrame.")

        if output_path.endswith(".csv"):
            self.df.to_csv(output_path, index=False)
        else:
            raise ValueError("Unsupported file format. Use .csv")
