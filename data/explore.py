import pandas as pd

if __name__ == "__main__":
    df = pd.read_csv("data/raw/student_performance.csv")
    print("Columns and types:")
    print(df.dtypes)
    print("\nFirst few rows:")
    print(df.head())
