import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime, timedelta
import io

class WeatherScraper:
    """
    A class to scrape historical daily weather data from publicly accessible
    weather archive websites.
    """

    def __init__(self, city: str, state_province: str, country: str):
        """
        Initializes the WeatherScraper with location details.

        Args:
            city: The name of the city.
            state_province: The name of the state or province.
            country: The name of the country.
        """
        self.city = city
        self.state_province = state_province
        self.country = country
        self.base_url = self._determine_base_url()
        if not self.base_url:
            raise ValueError("Unsupported location or unable to determine base URL.")

    def _determine_base_url(self) -> str | None:
        """
        Determines the appropriate base URL for scraping based on location.
        This is a placeholder and would need to be expanded to support
        various weather archive websites.

        For demonstration purposes, we'll assume a hypothetical site structure.
        In a real-world scenario, you'd need to identify actual reliable sources.

        Returns:
            The base URL for the weather archive, or None if unsupported.
        """
        # This is a simplified example. In reality, you'd need to map
        # country/state combinations to specific reliable archive sites.
        # Examples of potential sites (though not directly scrapable this way):
        # - NOAA National Climatic Data Center (NCDC) - requires more complex API interaction or specific data access
        # - Weather Underground (historically) - API access is now paid
        # - Open-Meteo (modern API, not scraping)
        # - Some university weather data archives might be accessible.

        # For this example, let's assume a hypothetical structure for demonstration:
        # e.g., https://www.example-weather-archives.com/history/{country}/{state_province}/{city}/?date=YYYY-MM-DD
        # The actual implementation would involve finding a real, accessible archive.
        # As a placeholder, we'll return a structure that implies a search mechanism.
        # For a truly production-ready tool, you would need to integrate with
        # APIs or scrape specific, well-structured, and stable archive sites.

        # Let's simulate a common pattern where a search is needed.
        # This might redirect to a search results page.
        # For now, we'll use a placeholder that implies searching by country.
        if self.country.lower() in ["united states", "usa", "us"]:
            return "https://www.example-us-weather-archives.com"
        elif self.country.lower() in ["canada", "ca"]:
            return "https://www.example-canada-weather-archives.com"
        else:
            # Add more countries or a more general approach if possible
            return None

    def _construct_url(self, date: datetime) -> str:
        """
        Constructs the URL for a specific date.

        Args:
            date: The datetime object for the desired date.

        Returns:
            The complete URL to scrape for the given date.
        """
        # This is a hypothetical URL construction. The actual structure depends
        # heavily on the chosen weather archive website.
        # Example: https://www.example-us-weather-archives.com/history/USA/California/Los_Angeles/?date=2023-10-27
        formatted_date = date.strftime("%Y-%m-%d")
        city_slug = self.city.replace(" ", "_").lower()
        state_slug = self.state_province.replace(" ", "_").lower()
        country_slug = self.country.replace(" ", "_").upper() # Example: USA

        # This part is highly dependent on the actual website structure.
        # Some might use query parameters, others path parameters.
        return f"{self.base_url}/history/{country_slug}/{state_slug}/{city_slug}/?date={formatted_date}"

    def scrape_day(self, date: datetime) -> dict | None:
        """
        Scrapes weather data for a single day.

        Args:
            date: The datetime object for the day to scrape.

        Returns:
            A dictionary containing weather data for the day, or None if scraping fails.
        """
        url = self._construct_url(date)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()  # Raise an exception for bad status codes
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {date.strftime('%Y-%m-%d')}: {e}")
            return None

        soup = BeautifulSoup(response.content, 'html.parser')

        # --- Data Extraction Logic (Highly Website-Specific) ---
        # This section requires detailed inspection of the target website's HTML
        # structure. You'll need to use browser developer tools to identify
        # the correct HTML tags, classes, and IDs for each data point.
        #
        # For demonstration, let's assume the following HTML structure:
        # <div class="weather-summary">
        #   <span class="avg-temp">25°C</span>
        #   <span class="max-temp">30°C</span>
        #   <span class="min-temp">20°C</span>
        #   <span class="precipitation">5 mm</span>
        #   <span class="humidity">60%</span>
        #   <span class="wind-speed">15 km/h</span>
        # </div>
        #
        # You would replace these `soup.find` calls with the actual selectors.

        data = {
            'date': date.strftime('%Y-%m-%d'),
            'city': self.city,
            'state_province': self.state_province,
            'country': self.country,
            'avg_temp_celsius': None,
            'max_temp_celsius': None,
            'min_temp_celsius': None,
            'precipitation_mm': None,
            'humidity_percent': None,
            'wind_speed_kmh': None,
        }

        # Example extraction (replace with actual selectors)
        try:
            # Hypothetical extraction for average temperature
            avg_temp_element = soup.find('span', class_='avg-temp')
            if avg_temp_element:
                temp_str = avg_temp_element.get_text(strip=True).replace('°C', '')
                data['avg_temp_celsius'] = float(temp_str)

            # Hypothetical extraction for maximum temperature
            max_temp_element = soup.find('span', class_='max-temp')
            if max_temp_element:
                temp_str = max_temp_element.get_text(strip=True).replace('°C', '')
                data['max_temp_celsius'] = float(temp_str)

            # Hypothetical extraction for minimum temperature
            min_temp_element = soup.find('span', class_='min-temp')
            if min_temp_element:
                temp_str = min_temp_element.get_text(strip=True).replace('°C', '')
                data['min_temp_celsius'] = float(temp_str)

            # Hypothetical extraction for precipitation
            precip_element = soup.find('span', class_='precipitation')
            if precip_element:
                precip_str = precip_element.get_text(strip=True).replace('mm', '')
                data['precipitation_mm'] = float(precip_str)

            # Hypothetical extraction for humidity
            humidity_element = soup.find('span', class_='humidity')
            if humidity_element:
                humidity_str = humidity_element.get_text(strip=True).replace('%', '')
                data['humidity_percent'] = float(humidity_str)

            # Hypothetical extraction for wind speed
            wind_speed_element = soup.find('span', class_='wind-speed')
            if wind_speed_element:
                wind_str = wind_speed_element.get_text(strip=True).replace('km/h', '')
                data['wind_speed_kmh'] = float(wind_str)

        except Exception as e:
            print(f"Error parsing data for {date.strftime('%Y-%m-%d')}: {e}")
            # Return partially filled data or None depending on desired error handling
            return None

        return data

    def scrape_date_range(self, start_date: str, end_date: str) -> list[dict]:
        """
        Scrapes weather data for a given date range.

        Args:
            start_date: The start date in 'YYYY-MM-DD' format.
            end_date: The end date in 'YYYY-MM-DD' format.

        Returns:
            A list of dictionaries, where each dictionary represents data for a single day.
        """
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return []

        if start > end:
            print("Start date cannot be after end date.")
            return []

        all_data = []
        current_date = start
        while current_date <= end:
            print(f"Scraping data for: {current_date.strftime('%Y-%m-%d')}...")
            day_data = self.scrape_day(current_date)
            if day_data:
                all_data.append(day_data)
            current_date += timedelta(days=1)
            # Add a small delay to be polite to the server
            # time.sleep(1) # Consider adding if making many requests

        return all_data

class DataManager:
    """
    Manages storing and retrieving weather data, either in CSV or in-memory structures.
    """

    def __init__(self):
        """
        Initializes the DataManager.
        """
        self.all_data = [] # In-memory storage

    def load_from_csv(self, filename: str = 'weather_history.csv') -> bool:
        """
        Loads weather data from a CSV file into memory.

        Args:
            filename: The name of the CSV file.

        Returns:
            True if data was loaded successfully, False otherwise.
        """
        try:
            with open(filename, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                self.all_data = list(reader)
            print(f"Successfully loaded {len(self.all_data)} records from {filename}")
            return True
        except FileNotFoundError:
            print(f"File not found: {filename}")
            return False
        except Exception as e:
            print(f"Error loading from CSV file {filename}: {e}")
            return False

    def save_to_csv(self, data: list[dict], filename: str = 'weather_history.csv'):
        """
        Saves a list of weather data records to a CSV file.

        Args:
            data: A list of dictionaries, each representing a day's weather data.
            filename: The name of the CSV file to create.
        """
        if not data:
            print("No data to save to CSV.")
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                # Assuming all dictionaries have the same keys, take keys from the first record
                fieldnames = data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for record in data:
                    writer.writerow(record)
            print(f"Successfully saved {len(data)} records to {filename}")
        except IOError as e:
            print(f"Error writing to CSV file {filename}: {e}")

    def add_data(self, data: list[dict]):
        """
        Adds new weather data records to the in-memory storage.

        Args:
            data: A list of dictionaries, each representing a day's weather data.
        """
        self.all_data.extend(data)
        print(f"Added {len(data)} records to in-memory storage. Total: {len(self.all_data)}")

    def get_data(self, city: str | None = None, state_province: str | None = None, country: str | None = None, start_date: str | None = None, end_date: str | None = None) -> list[dict]:
        """
        Retrieves weather data from the in-memory storage with optional filters.

        Args:
            city: Filter by city.
            state_province: Filter by state/province.
            country: Filter by country.
            start_date: Filter by start date (YYYY-MM-DD).
            end_date: Filter by end date (YYYY-MM-DD).

        Returns:
            A list of dictionaries representing the retrieved data.
        """
        results = self.all_data

        if city:
            results = [r for r in results if city.lower() in r.get('city', '').lower()]
        if state_province:
            results = [r for r in results if state_province.lower() in r.get('state_province', '').lower()]
        if country:
            results = [r for r in results if country.lower() in r.get('country', '').lower()]
        
        if start_date:
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                results = [r for r in results if datetime.strptime(r.get('date', '1900-01-01'), '%Y-%m-%d') >= start_dt]
            except ValueError:
                print("Invalid start_date format. Please use YYYY-MM-DD.")
                return []

        if end_date:
            try:
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                results = [r for r in results if datetime.strptime(r.get('date', '9999-12-31'), '%Y-%m-%d') <= end_dt]
            except ValueError:
                print("Invalid end_date format. Please use YYYY-MM-DD.")
                return []

        # Sort by date if present and filtering was applied
        if (start_date or end_date) and results:
            results.sort(key=lambda x: x.get('date', '1900-01-01'))

        return results

if __name__ == '__main__':
    # Example Usage:

    # --- Scraping Data ---
    try:
        # IMPORTANT: Replace with a real, supported location and website structure.
        # The example site `example-us-weather-archives.com` is hypothetical.
        # For actual scraping, you would need to:
        # 1. Identify a reliable public weather archive website.
        # 2. Inspect its HTML structure to find data selectors.
        # 3. Update `_determine_base_url` and `_construct_url`.
        # 4. Update the data extraction logic in `scrape_day`.
        #
        # For demonstration, we'll simulate successful scraping by
        # stubbing the `scrape_day` method if a real site isn't available.
        #
        # If you have a specific site in mind, you'd adjust the `city`,
        # `state_province`, and `country` to match its structure and data.

        print("--- Demonstrating Weather Data Scraping and Storage ---")

        # Example: Get historical data for New York City, USA
        city_name = "New York"
        state_name = "New York"
        country_name = "USA"
        start_date_str = "2023-10-20"
        end_date_str = "2023-10-22"

        # Instantiate scraper
        # If _determine_base_url returns None for a given location, this will raise an error.
        # For testing without a live scraper, you might mock this.
        scraper = WeatherScraper(city=city_name, state_province=state_name, country=country_name)

        # Scrape data for the date range
        print(f"\nScraping data for {city_name}, {state_name}, {country_name} from {start_date_str} to {end_date_str}...")
        scraped_data = scraper.scrape_date_range(start_date_str, end_date_str)

        if scraped_data:
            print(f"\nSuccessfully scraped {len(scraped_data)} days of data.")
            # print("Sample scraped data:")
            # for i, day in enumerate(scraped_data[:2]): # Print first 2 days
            #     print(f"Day {i+1}: {day}")

            # --- Storing and Managing Data ---
            data_manager = DataManager()

            # Save to CSV file
            print("\nSaving data to CSV file...")
            data_manager.save_to_csv(scraped_data, filename='weather_history_export.csv')

            # Add scraped data to in-memory storage
            data_manager.add_data(scraped_data)

            # Load data from CSV (demonstration of loading existing data)
            print("\nLoading data from existing CSV (if available)...")
            data_manager.load_from_csv('weather_history_export.csv')


            # --- Retrieving Data from In-Memory Storage ---
            print("\nRetrieving data from in-memory storage...")
            retrieved_data = data_manager.get_data(city="New York", start_date="2023-10-20")

            if retrieved_data:
                print(f"Retrieved {len(retrieved_data)} records from in-memory storage matching criteria.")
                # print("Sample retrieved data:")
                # for i, record in enumerate(retrieved_data[:2]):
                #     print(f"Record {i+1}: {record}")
            else:
                print("No data retrieved from in-memory storage.")

        else:
            print("\nNo data was scraped. Please check the location and ensure the scraper is configured for a valid archive website.")

    except ValueError as ve:
        print(f"Initialization error: {ve}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    print("\n--- End of Demonstration ---")