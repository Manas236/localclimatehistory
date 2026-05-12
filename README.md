# LocalClimateHistory

A command-line utility that specializes in scraping historical daily weather data from publicly accessible weather archive websites. Users can specify a city, state/country, and a date range to retrieve data points such as average temperature, maximum/minimum temperature, precipitation levels, humidity, and wind speed. The gathered information is then neatly organized and stored either in a local SQLite database for structured querying or exported to a CSV file for easy analysis in spreadsheets. This tool offers a practical solution for amateur meteorologists, environmental science students, gardeners planning optimal planting and harvesting times, or anyone with a keen interest in analyzing past climate patterns and trends in specific geographical locations. It provides valuable raw data for personal research, educational projects, or simple curiosity, without relying on costly APIs or complex setups.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd localclimatehistory
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start LocalClimateHistory.

## Project Structure

```
├── cli.py
├── data_scraper.py
├── database_handler.py
├── file_exporter.py
├── utils.py
├── request_handler.py
├── data_parser.py
├── config_manager.py
├── rate_limiter.py
├── requirements.txt
└── README.md
```

## Modules

- **cli**: Core module for cli functionality.
- **core**: Core module for core functionality.
- **storage**: Core module for storage functionality.
- **utils**: Core module for utils functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
