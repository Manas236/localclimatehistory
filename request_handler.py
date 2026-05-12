import requests

class RequestHandler:
    """
    Handles HTTP GET requests to fetch content from web URLs.
    This utility is designed for robustly scraping historical daily weather data from
    publicly accessible weather archive websites.
    """

    def __init__(self, default_timeout: int = 30):
        """
        Initializes the RequestHandler with a default timeout for HTTP requests.

        Args:
            default_timeout (int): The default timeout in seconds for HTTP requests.
                                   This value is used if a specific request does not
                                   override it with its own `custom_timeout`.
                                   Must be a positive integer.
        Raises:
            ValueError: If `default_timeout` is not a positive integer.
        """
        if not isinstance(default_timeout, int) or default_timeout <= 0:
            raise ValueError("default_timeout must be a positive integer.")
        self.default_timeout = default_timeout

    def fetch_url_content(self, url: str, params: dict = None, headers: dict = None,
                          allow_redirects: bool = True, custom_timeout: int = None) -> str:
        """
        Fetches the content (typically HTML text) from a given URL using an HTTP GET request.

        This method includes robust error handling for common network and HTTP issues,
        making it suitable for reliable web scraping operations.

        Args:
            url (str): The target URL to fetch.
            params (dict, optional): A dictionary of URL query parameters to append to the URL.
                                     For example, `{'city': 'London'}` would become `?city=London`.
                                     Defaults to None.
            headers (dict, optional): A dictionary of HTTP headers to send with the request.
                                      Useful for setting 'User-Agent', 'Referer', 'Accept', etc.
                                      Defaults to None.
            allow_redirects (bool, optional): If set to False, `requests` will not follow HTTP redirects.
                                              Defaults to True.
            custom_timeout (int, optional): A specific timeout in seconds for this individual request.
                                            If None, the `default_timeout` set during initialization will be used.
                                            Defaults to None.

        Returns:
            str: The decoded text content of the HTTP response. This is typically the HTML
                 source of a web page.

        Raises:
            requests.exceptions.ConnectionError: Raised for network-related errors (e.g., DNS failure,
                                                 refused connection, no internet connection).
            requests.exceptions.Timeout: Raised if the request exceeds the specified timeout duration.
            requests.exceptions.HTTPError: Raised for bad HTTP responses (status codes 4xx or 5xx).
                                           The error message will include the status code and a snippet
                                           of the response text for easier debugging.
            requests.exceptions.RequestException: A base exception for all `requests` library
                                                  exceptions, used here as a catch-all for
                                                  any other unexpected issues during the request.

        Example:
            >>> handler = RequestHandler(default_timeout=10)
            >>> try:
            >>>     html_content = handler.fetch_url_content("https://www.example.com/weather",
            >>>                                              params={'city': 'London', 'date': '2023-07-20'},
            >>>                                              headers={'User-Agent': 'LocalClimateHistory/1.0'})
            >>>     print("Successfully fetched content.")
            >>>     # Process html_content here
            >>> except requests.exceptions.RequestException as e:
            >>>     print(f"Error fetching URL: {e}")
        """
        effective_timeout = custom_timeout if custom_timeout is not None else self.default_timeout
        
        try:
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=effective_timeout,
                allow_redirects=allow_redirects
            )
            response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
            return response.text
        except requests.exceptions.ConnectionError as e:
            # Specific error for network connectivity issues
            raise requests.exceptions.ConnectionError(f"Network problem connecting to '{url}': {e}") from e
        except requests.exceptions.Timeout as e:
            # Specific error for request timing out
            raise requests.exceptions.Timeout(f"Request to '{url}' timed out after {effective_timeout} seconds: {e}") from e
        except requests.exceptions.HTTPError as e:
            # Specific error for HTTP status codes indicating client/server errors
            response_text_snippet = e.response.text[:200] if e.response.text else "No response body."
            raise requests.exceptions.HTTPError(
                f"HTTP error {e.response.status_code} ({e.response.reason}) for '{url}'. "
                f"Response snippet: {response_text_snippet}..."
            ) from e
        except requests.exceptions.RequestException as e:
            # General catch-all for any other requests-related issues
            raise requests.exceptions.RequestException(f"An unexpected error occurred while requesting '{url}': {e}") from e