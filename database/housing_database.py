import pandas as pd
from sqlalchemy import Integer, ForeignKey, Column, Float, String, create_engine, text
from sqlalchemy.orm import relationship, declarative_base, sessionmaker

# Temporary connection to MySQL server
root_engine = create_engine("mysql+pymysql://root:Robert_19^88@localhost")

# Drop the database if it exists then create the database again
with root_engine.connect() as conn:
    conn.execute(text("DROP DATABASE IF EXISTS project_db"))
    conn.execute(text("CREATE DATABASE project_db"))
    conn.commit()

# Main connection to MySQL server
engine = create_engine("mysql+pymysql://root:Robert_19^88@localhost/project_db", echo=True)

# Base to inherit from
Base = declarative_base()

# Create Tables as Classes for seamless integration with analytics
class House(Base):
    __tablename__ = 'houses'
    id = Column(Integer,primary_key=True)
    assessed = Column(Integer, nullable=False)
    address = Column(String(100), nullable=False)
    value = Column(Integer, nullable=False)
    community_code = Column(String(10), nullable=False)
    community = Column(String(100), nullable=False)
    built = Column(Integer, nullable=False)
    area = Column(Float, nullable=False)


Base.metadata.create_all(engine)

# Connect to the database for modification
Session = sessionmaker(bind=engine)
session = Session()

# Read previously cleaned dataset into frame
df = pd.read_csv('../notebooks/clean_property_values.csv')

# Populate the Classes with corresponding data from the cleaned dataset
for _, row in df.iterrows():
    house = House(
        assessed=row['ASSESSED'],
        address=row['ADDRESS'],
        value=row['VALUE'],
        community_code=row['COMMUNITY CODE'],
        community=row['COMMUNITY'],
        built=row['BUILT'],
        area=row['AREA']
    )
    session.add(house)

df = pd.read_csv('../notebooks/historical_clean_property_values.csv')

for _, row in df.iterrows():
    house = House(
        assessed=row['ASSESSED'],
        address=row['ADDRESS'],
        value=row['VALUE'],
        community_code=row['COMMUNITY CODE'],
        community=row['COMMUNITY'],
        built=row['BUILT'],
        area=row['AREA'])

    session.add(house)


#  push all the changes to the MySQL database

session.commit()


with engine.connect() as connection:
    result = connection.execute(text("SELECT * FROM houses LIMIT 5;"))
    result2= connection.execute(text("SELECT * FROM houses WHERE ASSESSED = 2023 LIMIT 5;"))
    for row in result:
        print(row)
    for row in result2:
        print(row)

