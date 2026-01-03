import os
import sys
import tty
import termios
from pathlib import Path
from colorama import Fore

from bank_transaction_risk.data import DataManager, TransactionCleaner
from bank_transaction_risk.features import FeaturesBuilder
from bank_transaction_risk.risk import RiskScorer, TransactionFlagger
from bank_transaction_risk.reporting import ReportGenerator


BLUE = Fore.BLUE
GREEN = Fore.GREEN
RED = Fore.RED
WHITE = Fore.WHITE


class ConsoleApp:
    def __init__(self):
        self.menu_items = [
            "1. Load Dataset",
            "2. Clean & Validate Data",
            "3. Build Features",
            "4. Score Customers",
            "5. Flag Suspicious Transactions",
            "6. Export Reports",
            "7. Display Summary in Console",
            "0. Exit"
        ]

        self.actions = [
            self.load_and_validate,
            self.clean_dataset,
            self.build_features,
            self.score_customers,
            self.flag_transactions,
            self.export_report,
            self.display_summary,
            self.exit_app,
        ]

        self.selected_idx = 0
        self.running = True


    def clear_screen(self) -> None:
        os.system("clear")

    def draw_menu(self) -> None:
        self.clear_screen()
        print("Use ↑ ↓ arrows. Press Enter to select.\n")

        for i, item in enumerate(self.menu_items):
            if i == self.selected_idx:
                print(f"{BLUE}> {item}{WHITE}")
            else:
                print(f"  {item}")

    def get_key(self) -> str:
        """Return one of: 'UP', 'DOWN', 'ENTER', ''."""
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch1 = sys.stdin.read(1)

            if ch1 == "\x1b":
                ch2 = sys.stdin.read(1)
                if ch2 == "[":
                    ch3 = sys.stdin.read(1)
                    if ch3 == "A":
                        return "UP"
                    if ch3 == "B":
                        return "DOWN"

            elif ch1 in ("\r", "\n"):
                return "ENTER"

            return ""
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


    def run(self) -> None:
        while self.running:
            self.draw_menu()
            key = self.get_key()

            if key == "UP":
                self.selected_idx = (self.selected_idx - 1) % len(self.menu_items)

            elif key == "DOWN":
                self.selected_idx = (self.selected_idx + 1) % len(self.menu_items)

            elif key == "ENTER":
                self.execute_selection()

    def execute_selection(self) -> None:
        self.clear_screen()
        action = self.actions[self.selected_idx]
        action()

        if self.running:
            input("\nPress Enter to return to menu...")



    def load_and_validate(self) -> None:
        print(f"{BLUE}Load Dataset Screen{WHITE}\n\n")

        path = input("Please Enter The Absoluate Path of The Dataset or Leave It Blank To Read From This Path (data/raw/raw_data.csv): \n")
        if not path:
            path = Path(__file__).parent.parent.parent.parent / "data" / "raw" / "raw_data.csv"
        print("\nLoading dataset...")

        try:
            manager = DataManager()
            self.df = manager.load_transactions(path)
            print(f"\n\n{GREEN}Transactions are loaded sucessfully{WHITE}")
        except Exception as e:
            self.df = None
            print(f"{RED}{e}{WHITE}")

        finally:
            self.cleaned_df = None
            self.features_df = None
            self.risk_score_df = None
            self.generated_report = False


    def clean_dataset(self) -> None:
        print("Cleaning transactions...\n")
        
        try:
            tc = TransactionCleaner(self.df)
            self.cleaned_df = tc.clean()
            tc.save_processed_data()
            print(f"\n{GREEN}Transactions cleaned successfully{WHITE}")

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (1. Load Dataset) FIRST!!{WHITE}")


    def build_features(self) -> None:
        print("Building customer features...\n")
        
        try:
            builder = FeaturesBuilder(self.cleaned_df)
            self.features_df = builder.engineer()
            builder.save_featured_data()
            print(f"\n{GREEN}Features generated{WHITE}")

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (2. Clean & Validate) FIRST!!{WHITE}")


    def score_customers(self) -> None:
        print("Computing risk scores...\n")
        
        try:
            rs = RiskScorer(self.features_df)
            self.risk_score_df = rs.score()
            rs.save_risk_score()
            print(f"\n{GREEN}Risk scores computed{WHITE}")

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (3. Build Features) FIRST!!{WHITE}")


    def flag_transactions(self) -> None:
        print("Flagging fraudulent transactions...\n")
        
        try:
            txn_flagger = TransactionFlagger(self.cleaned_df)
            txn_flagger.extract_flagged_transactions()
            txn_flagger.save_flagged_transactions()
            print(f"\n{GREEN}Fraudulent transactions extracted{WHITE}")

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (2. Clean & Validate) FIRST!!{WHITE}")


    def export_report(self) -> None:
        print("Generating risk report...\n")

        try:
            rp = ReportGenerator(self.risk_score_df)
            rp.generate()
            print(f"\n{GREEN}report.txt generated{WHITE}")
            self.generated_report = True

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (4. Score Customers) FIRST!!{WHITE}")


    def display_summary(self) -> None:
        print(f"{BLUE}Displaying Summary Screen{WHITE}\n\n")

        try:
            assert self.generated_report
            path = Path(__file__).parent.parent.parent.parent / "reports" / "report.txt"
            with open(path, 'r') as f:
                print(f.read())

        except Exception as e:
            print(f"{RED}YOU NEED TO RUN STEP (6. Export Reports) FIRST!!{WHITE}")


    def exit_app(self) -> None:
        print("👋 Exiting application...")
        self.running = False


def main():
    app = ConsoleApp()
    try:
        app.run()
    except KeyboardInterrupt:
        os.system("clear")
        app.exit_app()

if __name__ == "__main__":
    main()