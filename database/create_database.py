import math
import pandas as pd
from sqlalchemy import Integer, ForeignKey, Column, Float, String, create_engine, text
from sqlalchemy.orm import relationship, declarative_base, sessionmaker

def clean(v):
    if isinstance(v, float) and math.isnan(v):
        return None
    return v
# Temporary connection to MySQL server
root_engine = create_engine("mysql+pymysql://root:Punar_19@localhost")

# Drop the database if it exists then create the database again
with root_engine.connect() as conn:
    conn.execute(text("DROP DATABASE IF EXISTS project_db"))
    conn.execute(text("CREATE DATABASE project_db"))
    conn.commit()

# Main connection to MySQL server
engine = create_engine("mysql+pymysql://root:Punar_19@localhost/project_db", echo=True)

# Base to inherit from
Base = declarative_base()

# Create Tables as Classes for seamless integration with analytics
class Ward(Base):
    __tablename__ = 'ward'
    ward_id = Column(Integer, primary_key=True)
    communities = relationship("Community", back_populates="ward_ref")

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

        # google SQL, port forwarding,
