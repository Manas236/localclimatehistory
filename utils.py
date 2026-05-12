import datetime
import os
import re
import logging

# --- Date and Time Utilities ---

def validate_date_range(start_date_str: str, end_date_str: str) -> tuple[datetime.date, datetime.date]:
    """
    Validates and parses a start and end date string.

    Args:
        start_date_str: The start date in 'YYYY-MM-DD' format.
        end_date_str: The end date in 'YYYY-MM-DD' format.

    Returns:
        A tuple containing (start_date_object, end_date_object) as datetime.date objects.

    Raises:
        ValueError: If the date strings are not in 'YYYY-MM-DD' format,
                    or if the start date is after the end date.
    """
    try:
        start_date = datetime.datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError as e:
        raise ValueError(f"Invalid date format. Dates must be in YYYY-MM-DD format. Error: {e}")

    if start_date > end_date:
        raise ValueError("Start date cannot be after end date.")
    
    return start_date, end_date

def get_date_range_list(start_date: datetime.date, end_date: datetime.date) -> list[datetime.date]:
    """
    Generates a list of all dates within a given date range (inclusive).

    Args:
        start_date: The start date as a datetime.date object.
        end_date: The end date as a datetime.date object.

    Returns:
        A list of datetime.date objects, from start_date to end_date.
    """
    if start_date > end_date:
        # This case should ideally be caught by validate_date_range, but for robustness
        # and if this function is called with programmatically generated dates, it's good to check.
        raise ValueError("Start date cannot be after end date.")

    delta = end_date - start_date
    dates = []
    for i in range(delta.days + 1):
        dates.append(start_date + datetime.timedelta(days=i))
    return dates

# --- File System Utilities ---

def sanitize_filename(filename: str) -> str:
    """
    Sanitizes a string to be a valid filename, replacing invalid characters with underscores.

    Args:
        filename: The original string to sanitize.

    Returns:
        A sanitized string suitable for use as a filename.
    """
    # Remove characters that are invalid in most file systems (Windows/Unix common invalid chars)
    sanitized = re.sub(r'[<>:"/\\|?*\s]+', '_', filename)
    
    # Remove leading/trailing underscores that might result from replacement
    sanitized = sanitized.strip('_')
    
    # Ensure the filename is not empty after sanitization
    if not sanitized:
        return "untitled_file"
        
    # Limit filename length for cross-platform compatibility (e.g., 255 chars)
    return sanitized[:200] # Use 200 to be safe, allowing for extensions etc.

def ensure_directory_exists(path: str) -> None:
    """
    Ensures that a directory specified by 'path' exists. If it doesn't, it creates it.

    Args:
        path: The path to the directory.
    """
    try:
        os.makedirs(path, exist_ok=True)
    except OSError as e:
        logging.error(f"Failed to create directory '{path}': {e}")
        # Re-raise the exception as directory creation failure is often critical.
        raise

# --- Logging Utilities ---

def setup_logging(log_level: str = 'INFO', log_file: str = None) -> logging.Logger:
    """
    Configures the application's logging.

    Args:
        log_level: The minimum logging level ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL').
                   Defaults to 'INFO'.
        log_file: Optional path to a log file. If None, logs only to console.

    Returns:
        The configured logger instance.
    """
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {log_level}')

    # Create a logger instance for the project
    logger = logging.getLogger('LocalClimateHistory')
    logger.setLevel(numeric_level)
    
    # Prevent adding multiple handlers if setup_logging is called multiple times
    if not logger.handlers:
        # Create a console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(numeric_level)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # If a log file is specified, add a file handler
        if log_file:
            try:
                # Ensure the directory for the log file exists
                log_dir = os.path.dirname(log_file)
                if log_dir: # Only if log_file includes a directory path
                    ensure_directory_exists(log_dir)

                file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
                file_handler.setLevel(numeric_level)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            except Exception as e:
                # Log to console if file logging setup fails, but don't prevent program start
                logger.warning(f"Could not set up file logging to '{log_file}': {e}")

    return logger

# --- Location Utilities ---

def format_location_string(city: str, state: str = None, country: str = None) -> str:
    """
    Formats location components into a standardized string for display or internal use.

    Args:
        city: The city name (required).
        state: The state or region name (optional).
        country: The country name (optional).

    Returns:
        A formatted string like "City", "City, State", "City, Country", or "City, State, Country".
    """
    parts = [city.strip()]
    if state and state.strip():
        parts.append(state.strip())
    if country and country.strip():
        parts.append(country.strip())
    
    return ", ".join(parts)

def parse_location_string(location_str: str) -> dict:
    """
    Parses a formatted location string back into city, state, country components.
    This function uses simple heuristics and may not be perfectly accurate for all inputs,
    especially in ambiguous cases like "City, Region" where "Region" could be a state or country.

    Args:
        location_str: A string representing a location, typically in "City",
                      "City, State", "City, Country", or "City, State, Country" format.

    Returns:
        A dictionary with keys 'city', 'state', 'country'.
    """
    parts = [p.strip() for p in location_str.split(',') if p.strip()]
    
    city = parts[0] if parts else None
    state = None
    country = None

    if len(parts) == 2:
        # Ambiguous: could be "City, State" or "City, Country"
        # Heuristic: assume if the second part is a common country or short code, it's a country.
        # This is not robust without a proper lookup.
        second_part = parts[1]
        common_countries_abbr = ['USA', 'UK', 'CA', 'DE', 'FR', 'JP', 'AU', 'IN', 'CN', 'BR', 'MX']
        common_countries_full = ['United States', 'United Kingdom', 'Canada', 'Germany', 'France', 'Japan', 'Australia', 'India', 'China', 'Brazil', 'Mexico']
        
        if second_part.upper() in common_countries_abbr or second_part in common_countries_full:
            country = second_part
        else:
            state = second_part
    elif len(parts) >= 3:
        city = parts[0]
        state = parts[1]
        country = parts[2]
        # Ignore extra parts for simplicity, as most weather data APIs and archives
        # typically work with City, State, Country.

    return {
        'city': city,
        'state': state,
        'country': country
    }