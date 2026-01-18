## Project Overview

A data-driven Streamlit dashboard that explores development activity, population demographics, housing prices, and household income across Calgary communities.

The application is organized into multiple interactive pages:
- New Development - Development permits, long-term trends, top communities, and permit locations.
- Population -  Demographics, household size, age groups, and their relationship to housing prices.
- Housing Prices - Housing price analysis across communities.
- Household Income - Income distributions and comparisons across Calgary.

All pages are backed by a MySQL database and rendered using Streamlit + Plotly/Altair.


## Data Sources

The raw datasets used in this project were obtained from publicly available City of Calgary open data resources.

- **Development Permits**: City of Calgary Open Data Portal.
- **Community Demographics**: City of Calgary Open Data Portal.
- **Housing Prices & Income Data**: Aggregated municipal and census-based datasets.

All raw data was retrieved in **November 2025** and subsequently cleaned, normalized, and transformed before being loaded into a MySQL database for analysis.
This project uses a static snapshot of the data and does not rely on live or continuously updated sources.


## Tech Stack

- Python
- Streamlit (multi-page app)
- MySQL
- Pandas
- Plotly & Altair
- SQLAlchemy/PyMySQL


## How to Run the Project

- Clone the repository
    git clone <your-github-repo-URL>
    cd <repo-folder>

- Create and activate a virtual environment
    python -m venv venv
    
    

- Install dependencies

- Generate cleaned datasets (**REQUIRED**)
    Open the **notebooks** folder, run all the files from top to bottom, confirm that cleaned files are created inside the **data_clean/** directory.

**IMPORTANT:** This project requires generating cleaned datasets **before** running the Streamlit app.
The Streamlit dashboard depends on data produced by Jupyter notebooks that preprocess and clean the raw data.

- Set up the database connection (**IMPORTANT**)
    This project connects to a local MySQL database. For security reasons, **database passwords are NOT stored in the code.**
    
    In the source files, you will see placeholders like: 
    password = "PASSWORD"
    
    What this means:
    - **PASSWORD** is not a real password.
    - Must be replaced with users own MySQL password on their local machine.
  
    Example:
    password="your_mysql_password_here"

- Run the Streamlit app
    Create and activate a virtual environment and run Streamlit from the terminal:

    source venv/bin/activate # macOS / Linux
    venv\Scripts\activate # Windows
    Streamlit run streamlit_app/main.py


## Security Notes

- All database credentials have been sanitized before publishing.
- Any instance of **PASSWORD** must be replaced locally.
- This repository is intended for **educational and profolio purposes only.**


## Notes

- This project assumes that the user already have a MySQL database populated with the required tables.
- The schema and data were designed as part of a university course.
- Visualizations are optimized for clarity rather than production-scale deployment.


## Author

Mohammad Akif Hasan
Computer Science (BSc), University of Calgary
Email: akif.hasan28@gmail.com