import csv
import os
from typing import List, Dict, Any

class CSVExporter:
    """
    Exports weather data to a CSV file.

    This class provides a static method to take a list of dictionaries,
    representing daily weather data, and write them to a specified CSV file.
    It handles creating necessary directories and robust CSV formatting.
    """

    @staticmethod
    def export_to_csv(data: List[Dict[str, Any]], file_path: str) -> None:
        """
        Exports a list of weather data dictionaries to a CSV file.

        The keys of the dictionaries are used as the header row in the CSV file.
        All dictionaries in the `data` list are expected to have a consistent
        set of keys for optimal CSV output.

        Args:
            data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary
                                         represents a day's weather data.
                                         Example structure for each dictionary:
                                         {
                                             'date': 'YYYY-MM-DD',
                                             'city': 'CityName',
                                             'state': 'StateName (optional)',
                                             'country': 'CountryName',
                                             'avg_temp_c': 15.5,
                                             'max_temp_c': 20.1,
                                             'min_temp_c': 10.2,
                                             'precipitation_mm': 5.0,
                                             'humidity_percent': 75,
                                             'wind_speed_kmh': 20.0
                                         }
            file_path (str): The full path including the filename for the output CSV file.

        Raises:
            ValueError: If the input data list is empty.
            IOError: If there's an issue with file permissions, path creation,
                     or writing to the specified file path.
            Exception: For any other unexpected errors during the export process.
        """
        if not data:
            raise ValueError("Data to export cannot be empty.")

        # Determine fieldnames from the keys of the first dictionary
        # This assumes all dictionaries in the list have the same keys,
        # or at least that the first dictionary's keys define the desired columns.
        fieldnames = list(data[0].keys())

        # Ensure the output directory exists
        output_dir = os.path.dirname(file_path)
        if output_dir and not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except OSError as e:
                raise IOError(f"Could not create directory '{output_dir}': {e}") from e

        try:
            # Use 'w' mode for writing (will overwrite existing file)
            # newline='' is essential for csv module to prevent extra blank rows on Windows
            # encoding='utf-8' for broad character support
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                # DictWriter automatically maps dictionary keys to CSV columns
                # extrasaction='ignore' means if a dict has keys not in fieldnames, they are ignored
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')

                writer.writeheader()  # Write the header row
                writer.writerows(data) # Write all data rows

            print(f"Successfully exported {len(data)} records to '{os.path.abspath(file_path)}'")

        except PermissionError as e:
            raise IOError(f"Permission denied to write to '{file_path}'. Check file permissions.") from e
        except FileNotFoundError as e:
            # This might occur if a component of the path is incorrect
            raise IOError(f"Could not find path or directory for '{file_path}'.") from e
        except Exception as e:
            # Catch any other unexpected errors during file operation
            raise Exception(f"An unexpected error occurred during CSV export to '{file_path}': {e}") from e


if __name__ == '__main__':
    # --- Example Usage and Basic Tests ---

    # Sample weather data
    sample_weather_data = [
        {
            'date': '2023-01-01',
            'city': 'London',
            'country': 'UK',
            'avg_temp_c': 5.0,
            'max_temp_c': 7.0,
            'min_temp_c': 3.0,
            'precipitation_mm': 2.5,
            'humidity_percent': 85,
            'wind_speed_kmh': 15.0
        },
        {
            'date': '2023-01-02',
            'city': 'London',
            'country': 'UK',
            'avg_temp_c': 4.5,
            'max_temp_c': 6.0,
            'min_temp_c': 2.5,
            'precipitation_mm': 1.0,
            'humidity_percent': 80,
            'wind_speed_kmh': 12.0
        },
        {
            'date': '2023-01-03',
            'city': 'London',
            'country': 'UK',
            'avg_temp_c': 6.0,
            'max_temp_c': 8.0,
            'min_temp_c': 4.0,
            'precipitation_mm': 0.0,
            'humidity_percent': 70,
            'wind_speed_kmh': 20.0
        }
    ]

    # Sample data with different keys to test extrasaction='ignore'
    sample_weather_data_paris = [
        {
            'date': '2023-01-01',
            'city': 'Paris',
            'country': 'France',
            'avg_temp_c': 6.0,
            'max_temp_c': 8.0,
            'min_temp_c': 4.0,
            'precipitation_mm': 0.5,
            'humidity_percent': 90,
            'wind_speed_kmh': 10.0,
            'notes': 'Some additional note' # This key will be ignored
        },
        {
            'date': '2023-01-02',
            'city': 'Paris',
            'country': 'France',
            'avg_temp_c': 7.0,
            'max_temp_c': 9.0,
            'min_temp_c': 5.0,
            'precipitation_mm': 0.0,
            'humidity_percent': 85,
            'wind_speed_kmh': 15.0
        }
    ]

    # Define test file paths
    test_file_1 = "weather_data_london.csv"
    test_dir = "output_data_exports"
    test_file_2 = os.path.join(test_dir, "paris_weather.csv")
    test_file_empty_data = "empty_test.csv"

    print("--- Starting CSV Exporter Tests ---")

    # Test Case 1: Exporting valid data to a file in the current directory
    print("\n[Test 1] Exporting valid data to current directory...")
    try:
        CSVExporter.export_to_csv(sample_weather_data, test_file_1)
        # Optional: Read back and print for verification
        with open(test_file_1, 'r', encoding='utf-8') as f:
            print(f"\nContent of '{test_file_1}':\n{f.read()}")
    except Exception as e:
        print(f"ERROR in Test 1: {e}")

    # Test Case 2: Exporting valid data to a file in a new subdirectory
    print("\n[Test 2] Exporting valid data to a new subdirectory...")
    try:
        CSVExporter.export_to_csv(sample_weather_data_paris, test_file_2)
        # Optional: Read back and print for verification
        with open(test_file_2, 'r', encoding='utf-8') as f:
            print(f"\nContent of '{test_file_2}':\n{f.read()}")
    except Exception as e:
        print(f"ERROR in Test 2: {e}")

    # Test Case 3: Exporting empty data (should raise ValueError)
    print("\n[Test 3] Attempting to export empty data (expecting ValueError)...")
    try:
        CSVExporter.export_to_csv([], test_file_empty_data)
        print("ERROR: Expected ValueError but no error was raised for empty data.")
    except ValueError as e:
        print(f"SUCCESS: Caught expected ValueError: {e}")
    except Exception as e:
        print(f"ERROR: Caught unexpected exception for empty data: {e}")

    # Test Case 4: Testing overwrite (exporting same data to Test 1 file again)
    print("\n[Test 4] Overwriting existing file (exporting to same file as Test 1)...")
    try:
        # Change a value to easily spot the overwrite
        sample_weather_data[0]['avg_temp_c'] = 99.9
        CSVExporter.export_to_csv(sample_weather_data, test_file_1)
        with open(test_file_1, 'r', encoding='utf-8') as f:
            print(f"\nContent of '{test_file_1}' after overwrite:\n{f.read()}")
    except Exception as e:
        print(f"ERROR in Test 4: {e}")


    # --- Cleanup Test Files and Directories ---
    print("\n--- Cleaning up test files and directories ---")
    if os.path.exists(test_file_1):
        os.remove(test_file_1)
        print(f"Removed '{test_file_1}'")
    if os.path.exists(test_file_2):
        os.remove(test_file_2)
        print(f"Removed '{test_file_2}'")
    if os.path.exists(test_file_empty_data):
        os.remove(test_file_empty_data)
        print(f"Removed '{test_file_empty_data}'")
    
    if os.path.exists(test_dir):
        # Check if the directory is empty before removing it
        if not os.listdir(test_dir):
            os.rmdir(test_dir)
            print(f"Removed directory '{test_dir}'")
        else:
            print(f"Directory '{test_dir}' is not empty, skipping removal.")

    print("\n--- CSV Exporter Tests Finished ---")