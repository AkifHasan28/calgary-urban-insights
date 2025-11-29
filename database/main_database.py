import math

import pandas as pd
from sqlalchemy import Integer, ForeignKey, Column, Float, String, create_engine, text
from sqlalchemy.orm import relationship, declarative_base, sessionmaker

def clean(v):
    if isinstance(v, float) and math.isnan(v):
        return None
    return v


# Temporary connection to MySQL server
# Steps to create database ->
# 1. run all the cleaning scripts in /notebooks folder. Some might take a while so wait until they are done.
# 2. change the password to your own which you set up in MySQL:  root_engine = create_engine("mysql+pymysql://root:ENTER PASSWORD@localhost")
# 3. Run the script. Takes a while to complete.
# 4. After the script is done running, check HeidiSQL to verify the creation of database. Make sure that the database is populated with data.
root_engine = create_engine("mysql+pymysql://root:akif28102003@localhost")

# Drop the database if it exists then create the database again
with root_engine.connect() as conn:
    conn.execute(text("DROP DATABASE IF EXISTS project_db"))
    conn.execute(text("CREATE DATABASE project_db"))
    conn.commit()

# Main connection to MySQL server
# change the password to your own which you set up in MySQL:  mysql+pymysql://root:ENTER PASSWORD HERE@localhost
engine = create_engine("mysql+pymysql://root:akif28102003@localhost/project_db", echo=True )

# Base to inherit from
Base = declarative_base()

# Create Tables as Classes for seamless integration with analytics
class Community(Base):
    __tablename__ = 'community'
    community_id = Column(String(20), primary_key=True)
    name = Column(String(100), nullable=False)
    ward = Column(Integer, ForeignKey('ward.ward_id') ,nullable=True)
    sector = Column(String(50), nullable=False)

    demographics = relationship("Demographics", back_populates="community")
    ward_ref = relationship("Ward", back_populates="communities")

class Demographics(Base):
    __tablename__ = 'demographics'
    community_id = Column(String(20), ForeignKey('community.community_id'), primary_key=True)
    number_of_residents = Column(Integer, nullable=True)
    number_of_dwellings = Column(Integer, nullable=True)
    ownership_count = Column(Integer, nullable=True)
    male_percentage = Column(Float, nullable=True)
    female_percentage = Column(Float, nullable=True)
    under_18_percentage = Column(Float, nullable=True)
    senior_percentage = Column(Float, nullable=True)
    population_density = Column(Float, nullable=True)

    community = relationship("Community", back_populates="demographics")

class Ward(Base):
    __tablename__ = 'ward'
    ward_id = Column(Integer, primary_key=True)

    communities = relationship("Community", back_populates="ward_ref")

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

class DevelopmentPermit(Base):
    __tablename__ = 'development_permits'
    permit_id      = Column(String(50), primary_key=True)
    community      = Column(String(100), nullable=True)
    community_code = Column(String(10), nullable=True)    # NEW
    issue_date     = Column(String(20), nullable=True)
    permit_class   = Column(String(150), nullable=True)
    work_type      = Column(String(150), nullable=True)
    description    = Column(String(1000), nullable=True)
    applicant      = Column(String(255), nullable=True)
    lat            = Column(Float, nullable=True)
    lon            = Column(Float, nullable=True)

# Create all tables
Base.metadata.create_all(engine)

# Connect to the database for modification
Session = sessionmaker(bind=engine)
session = Session()

# Read previously cleaned dataset into frame
df = pd.read_csv('../data_clean/Population_Community_Clean.csv')

# Populate the Classes with corresponding data from the cleaned dataset
for _, row in df.iterrows():
    community = Community(
        name=row['community'],
        community_id=row['community_code'],
        sector=row['sector'])
    session.add(community)

    demographics = Demographics(
        community_id=row['community_code'],
        number_of_residents=row['number_of_residents'],
        number_of_dwellings=row['number_of_dwellings'],
        ownership_count=row['ownership_count'],

        male_percentage=clean(row['percent_males']),
        female_percentage=clean(row['percent_females']),
        under_18_percentage=clean(row['percent_under_18']),
        senior_percentage=clean(row['percent_seniors']),
        population_density=clean(row['population_density'])
    )
    session.add(demographics)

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

# Read previously cleaned dataset into frame
df = pd.read_csv('../notebooks/historical_clean_property_values.csv')

# Populate the Classes with corresponding data from the cleaned dataset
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

# Read cleaned development permits dataset into frame
df = pd.read_csv('../data_clean/development_permits_clean.csv')
df = df.where(pd.notnull(df), None)
# Populate the DevelopmentPermit table
for _, row in df.iterrows():
    # work_type might have different column names in different versions
    work_type_val = clean(
        row.get('work_type') or
        row.get('work_class_group')  # fallback if column was renamed
    )

    # description might be 'desc' or 'description'
    desc_val = clean(
        row.get('desc') or
        row.get('description')
    )

    # community code can be lowercase or uppercase depending on cleaning
    community_code_val = (
        row.get('community_code') or
        row.get('COMMUNITY CODE')
    )

    permit = DevelopmentPermit(
        permit_id=row['permit_id'],
        community=row.get('community'),
        community_code=community_code_val,
        issue_date=row.get('issue_date'),
        permit_class=row.get('permit_class'),
        work_type=work_type_val,
        description=desc_val,
        applicant=clean(row.get('applicant')),
        lat=clean(row.get('lat')),
        lon=clean(row.get('lon'))
    )
    session.add(permit)

# push all the changes to the MySQL database
session.commit()

# Print the first 5 records in tables community and demographics
with engine.connect() as connection:
    result = connection.execute(text("SELECT * FROM community LIMIT 5;"))
    for row in result:
        print(row)

with engine.connect() as connection:
    result = connection.execute(text("SELECT * FROM demographics LIMIT 5;"))
    for row in result:
        print(row)

with engine.connect() as connection:
    print("\nDevelopment permits sample:")
    result = connection.execute(text("SELECT * FROM development_permits LIMIT 5;"))
    for row in result:
        print(row)