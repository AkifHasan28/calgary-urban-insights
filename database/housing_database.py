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
    number_of_residents = Column(Integer, nullable=False,)
    number_of_dwellings = Column(Integer, nullable=False)
    ownership_count = Column(Integer, nullable=False)
    male_percentage = Column(Float, nullable=False)
    female_percentage = Column(Float, nullable=False)
    under_18_percentage = Column(Float, nullable=False)
    senior_percentage = Column(Float, nullable=False)
    population_density = Column(Float, nullable=False)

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
        male_percentage=row['percent_males'],
        female_percentage=row['percent_females'],
        under_18_percentage=row['percent_under_18'],
        senior_percentage=row['percent_seniors'],
        population_density=row['population_density']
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
