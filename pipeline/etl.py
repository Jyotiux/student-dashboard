import logging
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

RAW_PATH = "data/raw/student_performance.csv"
DB_URL = "sqlite:///data/processed/students.db"


def extract(path: str) -> pd.DataFrame:
    logging.info(f"Extracting data from {path}")
    try:
        df = pd.read_csv(path)
    except Exception as e:
        logging.error(f"Failed to read raw data: {e}")
        raise
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    logging.info("Cleaning data")
    # drop duplicates
    df = df.drop_duplicates()
    # convert types
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    # handle missing
    df = df.dropna()
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    logging.info("Transforming data")
    # example derived columns
    df["pass_fail"] = df["score"].apply(lambda x: "pass" if x >= 60 else "fail")
    df["year"] = df["date"].dt.year
    return df


def load(df: pd.DataFrame, db_url: str) -> None:
    logging.info(f"Loading data into {db_url}")
    engine = create_engine(db_url)
    try:
        df.to_sql("students", engine, if_exists="replace", index=False)
    except SQLAlchemyError as e:
        logging.error(f"Failed to write to database: {e}")
        raise


def main():
    df = extract(RAW_PATH)
    df = clean(df)
    df = transform(df)
    # ensure processed directory exists
    import os
    os.makedirs(os.path.dirname(DB_URL.replace('sqlite:///', '')), exist_ok=True)
    load(df, DB_URL)
    logging.info("ETL process completed successfully")


if __name__ == "__main__":
    main()
