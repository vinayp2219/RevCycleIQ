import pandas as pd
from db_connection import engine
query="""
select * from claims limit 10;
"""
claims_df = pd.read_sql(query,engine)
print("\nClaims Data:")
print(claims_df)
print("\nDataset Information:")
print(claims_df.info())