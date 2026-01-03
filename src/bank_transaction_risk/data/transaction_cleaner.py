import pandas as pd
from pathlib import Path

class TransactionCleaner:
    """
    Responsible for cleaning and validating transaction data.
    """

    def __init__(self, df: pd.DataFrame):
        """
        Initialize the TransactionCleaner with a raw transaction DataFrame.

        Parameters
        ----------
        df : pd.DataFrame
            Raw transaction dataset to be cleaned.
        """
        self.df = df.copy()


    def remove_duplicates(self) -> None:
        """
        Remove duplicate transaction records from the dataset.

        This method drops fully duplicated rows to ensure that
        each transaction is represented only once.

        Returns
        -------
        None
        """
        before = len(self.df)
        self.df.drop_duplicates(inplace=True)
        after = len(self.df)
        print(f"Removed {before - after} duplicate rows")


    def handle_missing_values(self) -> None:
        """
        Handle missing values in the transaction dataset.

        Remove any records with nan because it's a sensetive 
        data and we can fill it in any way.

        Returns
        -------
        None
        """
        before = len(self.df)
        self.df.dropna(inplace=True)
        after = len(self.df)
        print(f"Removed {before - after} missing rows")


    def fix_data_types(self) -> None:
        """
        Validate transaction amounts.

        This method removes transactions with negative amounts,
        as such values are considered invalid in transaction logs.

        Returns
        -------
        None
        """
        int_columns = ["step", "isFraud", "isFlaggedFraud"]
        for col in int_columns:
            self.df[col] = self.df[col].astype(int)

        float_columns = [
            "amount",
            "oldbalanceOrg",
            "newbalanceOrig",
            "oldbalanceDest",
            "newbalanceDest",
        ]
        for col in float_columns:
            self.df[col] = self.df[col].astype(float)


    def validate_amounts(self) -> None:
        """
        Validate transaction amounts using balance consistency rules.

        This method filters the transaction dataset by enforcing financial
        consistency constraints between transaction amounts and account
        balances. A transaction is retained if at least one of the following
        conditions is met:

        - The transaction is labeled as fraudulent (`isFraud == 1`) or
        flagged as suspicious (`isFlaggedFraud == 1`).
        - The transaction amount is positive and the change in the origin
        account balance matches the transaction amount, and either:
            * The change in the destination account balance matches the
            transaction amount, or
            * The destination account is a merchant account.
        - The transaction amount is positive and the reverse balance change
        pattern is observed between origin and destination accounts.

        Transactions that do not satisfy these rules are considered invalid
        and are removed from the dataset.

        Returns
        -------
        None
        """
        before = len(self.df)

        self.df = self.df[(self.df["isFraud"] == 1) | (self.df["isFlaggedFraud"] == 1) | 
            ((self.df["amount"] > 0) & (self.df["oldbalanceOrg"] - self.df["newbalanceOrig"] == self.df["amount"]) & 
             ((self.df["newbalanceDest"] - self.df["oldbalanceDest"] == self.df["amount"]) | (self.df["nameDest"].str.contains("M")))) |
            ((self.df["amount"] > 0) & (self.df["newbalanceOrig"] - self.df["oldbalanceOrg"] == self.df["amount"]) & 
             ((self.df["oldbalanceDest"] - self.df["newbalanceDest"] == self.df["amount"])))]
        
        after = len(self.df)
        print(f"Removed {before - after} invalid amount rows")


    def convert_step_to_datetime(self) -> None:
        """
        Convert the simulation step column to a timestamp.

        This method transforms the `step` column, which represents the number
        of elapsed hours since the start of the simulation, into a proper
        datetime timestamp. The conversion uses a fixed reference start time
        (`2025-01-01 00:00:00`) and adds the step value as hourly offsets.

        After conversion, the original `step` column is renamed to
        `timestamp`.

        Returns
        -------
        None
        """
        self.df["step"] = pd.to_datetime('2025-01-01 00:00:00') + pd.to_timedelta(self.df["step"], unit='h')
        self.df.rename(columns={"step": "timestamp"}, inplace=True)


    def clean(self) -> pd.DataFrame:
        """
        Run the full transaction data cleaning pipeline.

        This method applies all cleaning steps in sequence:
        duplicate removal, missing value handling, data type
        correction, transaction validation, and outlier handling.

        Returns
        -------
        pd.DataFrame
            Cleaned and validated transaction dataset.
        """
        self.remove_duplicates()
        self.handle_missing_values()
        self.fix_data_types()
        self.validate_amounts()
        self.convert_step_to_datetime()

        return self.df


    def save_processed_data(self, output_path: str | None = None) -> None:
        """
        Save the cleaned transaction dataset to disk.

        This method persists the cleaned DataFrame produced by the
        TransactionCleaner to the specified file path. The output format
        is inferred from the file extension.

        Parameters
        ----------
        output_path : str
            Destination path for the cleaned dataset (e.g.,
            'data/processed/transactions_cleaned.csv').

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If the DataFrame is empty or the file format is unsupported.
        """
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent.parent / "data" / "processed" / "transactions_cleaned.csv"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path = str(output_path)

        if self.df.empty:
            raise ValueError("Cannot save an empty DataFrame.")

        if output_path.endswith(".csv"):
            self.df.to_csv(output_path, index=False)
        else:
            raise ValueError("Unsupported file format. Use .csv")
