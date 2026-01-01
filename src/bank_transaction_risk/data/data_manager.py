from pathlib import Path
import pandas as pd

class DataManager:
    """
    Responsible for loading and validating input datasets.
    """

    REQUIRED_TRANSACTION_COLUMNS = {
        "step",
        "type",
        "amount",
        "nameOrig",
        "nameDest",
        "isFraud",
        "isFlaggedFraud"
    }

    def load_transactions(self, file_path: str | Path) -> pd.DataFrame:
        """
        Load and validate the transaction dataset.

        Parameters
        ----------
        file_path : str or Path
            Path to the transactions CSV file.

        Returns
        -------
        pd.DataFrame
            Loaded transaction data.

        Raises
        ------
        FileNotFoundError
            If the file does not exist.
        ValueError
            If required columns are missing.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Transaction file not found: {path}")

        if path.suffix.lower() != ".csv":
            raise ValueError("Only CSV files are supported.")

        df = pd.read_csv(path)

        self._validate_transaction_columns(df)

        return df

    def _validate_transaction_columns(self, df: pd.DataFrame) -> None:
        """
        Validate that all required transaction columns exist.

        Parameters
        ----------
        df : pd.DataFrame

        Raises
        ------
        ValueError
            If any required columns are missing.
        """

        missing_columns = self.REQUIRED_TRANSACTION_COLUMNS - set(df.columns)

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {', '.join(missing_columns)}"
            )