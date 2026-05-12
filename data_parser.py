import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime, timedelta

class WeatherScraper:
    """
    A class to scrape historical daily weather data from publicly accessible
    weather archive websites.
    """
    def __init__(self, base_url):
        self.base_url = base_url

    def scrape_data(self, city, state_country, start_date, end_date):
        """
        Scrapes weather data for a specified city, state/country, and date range.

        Args:
            city (str): The name of the city.
            state_country (str): The state or country.
            start_date (str): The start date in 'YYYY-MM-DD' format.
            end_date (str): The end date in 'YYYY-MM-DD' format.

        Returns:
            list: A list of dictionaries, where each dictionary represents a day's
                  weather data. Returns an empty list if no data is found or
                  an error occurs.
        """
        all_weather_data = []
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            delta = end - start

            for i in range(delta.days + 1):
                current_date = start + timedelta(days=i)
                date_str = current_date.strftime('%Y-%m-%d')
                print(f"Scraping data for {city}, {state_country} on {date_str}...")

                # Construct the URL based on the hypothetical structure:
                # https://www.exampleweatherarchive.com/history/US/CA/San_Francisco/2023/10/26
                # Assuming state_country is like 'US/CA' and city needs to be URL-friendly.
                city_path = city.replace(' ', '_')
                year, month, day = date_str.split('-')
                url = f"{self.base_url}/history/{state_country}/{city_path}/{year}/{month}/{day}"

                response = requests.get(url)
                response.raise_for_status()  # Raise an exception for bad status codes
                soup = BeautifulSoup(response.content, 'html.parser')

                # --- Data Extraction Logic ---
                # This section is crucial and needs to be tailored to the specific
                # HTML structure of the target website.
                # The following is a placeholder example.
                daily_data = {
                    'date': date_str,
                    'city': city,
                    'state_country': state_country,
                    'avg_temp': None,
                    'max_temp': None,
                    'min_temp': None,
                    'precipitation': None,
                    'humidity': None,
                    'wind_speed': None,
                }

                # Example parsing logic (replace with actual selectors and parsing)
                weather_table = soup.find('table', {'class': 'weather-data'})
                if weather_table:
                    rows = weather_table.find_all('tr')
                    for row in rows:
                        header = row.find('th')
                        data_cell = row.find('td')
                        if header and data_cell:
                            header_text = header.get_text().strip().lower()
                            data_text = data_cell.get_text().strip()

                            if 'average temperature' in header_text:
                                daily_data['avg_temp'] = data_text
                            elif 'maximum temperature' in header_text:
                                daily_data['max_temp'] = data_text
                            elif 'minimum temperature' in header_text:
                                daily_data['min_temp'] = data_text
                            elif 'precipitation' in header_text:
                                daily_data['precipitation'] = data_text
                            elif 'humidity' in header_text:
                                daily_data['humidity'] = data_text
                            elif 'wind speed' in header_text:
                                daily_data['wind_speed'] = data_text
                else:
                    print(f"Warning: Could not find weather data table for {date_str}.")

                # Only add data if some information was extracted beyond basic identifiers
                if any(daily_data[key] is not None for key in daily_data if key not in ['date', 'city', 'state_country']):
                    all_weather_data.append(daily_data)

        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
        except ValueError as e:
            print(f"Error parsing date or constructing URL: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

        return all_weather_data

class CSVDataStorage:
    """
    Handles storing the scraped weather data in a CSV file.
    All database-related functionality (SQLite) has been removed.
    """
    def save_to_csv(self, data, filename='weather_export.csv'):
        """
        Saves a list of weather data dictionaries to a CSV file.

        Args:
            data (list): A list of dictionaries, where each dictionary represents
                         a day's weather data.
            filename (str): The name of the CSV file to create.
        """
        if not data:
            print("No data to save to CSV.")
            return

        # Collect all unique keys from all data dictionaries to form the header
        all_keys = set()
        for record in data:
            all_keys.update(record.keys())
        keys = sorted(list(all_keys)) # Sort for consistent column order

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as output_file:
                dict_writer = csv.DictWriter(output_file, fieldnames=keys)
                dict_writer.writeheader()
                dict_writer.writerows(data)
            print(f"Successfully exported {len(data)} records to {filename}.")
        except IOError as e:
            print(f"Error writing to CSV file {filename}: {e}")

class DataParser:
    """
    Orchestrates the process of scraping and storing weather data.
    This version only supports CSV file output.
    """
    def __init__(self, weather_website_url="https://www.exampleweatherarchive.com"):
        self.scraper = WeatherScraper(base_url=weather_website_url)
        self.storage = CSVDataStorage() # Only CSV storage is available

    def process_data(self, city, state_country, start_date, end_date, filename='weather_export.csv'):
        """
        Scrapes weather data and stores it in a CSV file.

        Args:
            city (str): The name of the city.
            state_country (str): The state or country.
            start_date (str): The start date in 'YYYY-MM-DD' format.
            end_date (str): The end date in 'YYYY-MM-DD' format.
            filename (str): The name of the CSV file to create. Defaults to 'weather_export.csv'.
        """
        print(f"Starting data processing for {city}, {state_country} from {start_date} to {end_date} (saving to CSV)...")
        scraped_data = self.scraper.scrape_data(city, state_country, start_date, end_date)

        if scraped_data:
            self.storage.save_to_csv(scraped_data, filename=filename)
        else:
            print("No weather data was scraped.")

# Example Usage (for demonstration purposes, not part of the final module code)
if __name__ == '__main__':
    # --- IMPORTANT ---
    # The 'weather_website_url' and the scraping logic within WeatherScraper
    # are placeholders. You WILL need to inspect the HTML structure of the
    # actual website you intend to scrape and update the selectors and parsing
    # code accordingly.
    # For instance, if you are scraping from NOAA or another archive,
    # the URL structure and the way data is presented in HTML will differ significantly.

    # Placeholder for the actual website URL you will be scraping from.
    # Ensure the website allows scraping and check its terms of service.
    # For demonstration, we'll use a dummy URL.
    TARGET_WEATHER_WEBSITE = "https://www.exampleweatherarchive.com" # <<< REPLACE THIS

    parser = DataParser(weather_website_url=TARGET_WEATHER_WEBSITE)

    # --- Example 1: Save San Francisco data to a CSV File ---
    print("\n--- Saving San Francisco data to CSV ---")
    parser.process_data(
        city="San Francisco",
        state_country="US/CA", # Example format, adjust based on target website
        start_date="2023-10-25",
        end_date="2023-10-27",
        filename="san_francisco_weather.csv" # Specify a unique filename
    )

    # --- Example 2: Save New York data to a different CSV File ---
    print("\n--- Saving New York data to CSV ---")
    parser.process_data(
        city="New York",
        state_country="US/NY", # Example format, adjust based on target website
        start_date="2023-10-26",
        end_date="2023-10-26",
        filename="new_york_weather.csv" # Specify a unique filename
    )

    # Database-related examples (saving to DB, querying DB) have been removed
    # as sqlite3 is no longer used.