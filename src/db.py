import os
import sqlite3
import pandas as pd

def get_connection():
    """
    Establishes and returns a connection to the SQLite database.
    """
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "employee_analytics.db")
    # Return connection, use check_same_thread=False for Streamlit multi-threading safety
    return sqlite3.connect(db_path, check_same_thread=False)

def run_query(sql_file_path, params=None) -> pd.DataFrame:
    """
    Reads a SQL file, executes the query against the database (with optional parameters),
    and returns the results as a pandas DataFrame.
    
    Parameters:
        sql_file_path (str): The absolute or relative path to the SQL file.
        params (tuple or dict, optional): Parameter values to bind to the query.
        
    Returns:
        pd.DataFrame: Query results.
    """
    if not os.path.exists(sql_file_path):
        raise FileNotFoundError(f"SQL file not found at: {sql_file_path}")
        
    # Read the SQL query from the file
    with open(sql_file_path, "r", encoding="utf-8") as f:
        sql_query = f.read()
        
    conn = get_connection()
    try:
        # We execute using pandas read_sql to load directly into a DataFrame
        df = pd.read_sql_query(sql_query, conn, params=params or ())
        return df
    except Exception as e:
        print(f"Error executing query in {sql_file_path}: {e}")
        raise e
    finally:
        conn.close()
