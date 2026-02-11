# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
    docid:
    name:
    description: >
    version: 0.0.0.0.0.0
    authority: filesystem
    security: seclvl2
    <(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
import json
import time
from typing import Optional, Dict, List, Any, Union, Generator
from contextlib import contextmanager
import weakref

import aiohttp
import requests
from requests import Session

# ======================================3rd Party Library Modules=====================================================||
from pandas import DataFrame

# ======================================Solutions Brewer Library Modules==============================================||
from condor import condor
from ogma.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), '')
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(abspath(here), '_data_', 'apig.yaml')


class APIError(Exception):
    """Custom exception for API-related errors"""
    pass


class ConfigError(Exception):
    """Custom exception for configuration-related errors"""
    pass


class APIg:
    """Enhanced API Gateway with improved security, performance, and maintainability"""

    # Class-level constants
    DEFAULT_TIMEOUT = 30
    DEFAULT_MAX_RETRIES = 10
    DEFAULT_PAGE_SIZE = 100000
    RETRY_STATUS_CODES = {429, 500, 502, 503, 504}
    FATAL_STATUS_CODES = {401, 403, 404}

    def __init__(self, service: str, cfg: Optional[Dict] = None, apikey: Optional[str] = None):
        """Initialize APIg with improved type hints and validation"""
        if not service:
            raise ValueError("Service parameter is required")

        self.service = service
        self.config = condor.Instruct(pxcfg).override(cfg or {})

        # Secure API key handling
        self._apikey = None
        if apikey:
            self.set_api_key(apikey)

        # Initialize attributes with proper types
        self.base_end_point: Optional[str] = None
        self.end_point: Optional[str] = None
        self.end_points: List[str] = []
        self.parameters: Optional[Any] = None
        self.headers: Dict[str, str] = {}
        self.map: Optional[Dict] = None

        # Data management - use generators to reduce memory footprint
        self._data_cache_size = 1000  # Configurable cache size
        self.data: List[Dict] = []

        # Session management with weak references for cleanup
        self._websession: Optional[Union[Session, aiohttp.ClientSession]] = None
        self._session_refs: List[Any] = []

    @property
    def websession(self) -> Optional[Union[Session, aiohttp.ClientSession]]:
        """Property for session access with lazy initialization"""
        return self._websession

    @websession.setter
    def websession(self, session):
        """Setter with proper cleanup of old sessions"""
        if self._websession:
            self._cleanup_session()
        self._websession = session
        if session:
            self._session_refs.append(weakref.ref(session, self._session_cleanup_callback))

    def _cleanup_session(self):
        """Clean up existing session"""
        if self._websession:
            try:
                if hasattr(self._websession, 'close'):
                    self._websession.close()
            except Exception as e:
                logma.warning(f"Error closing session: {e}")

    def _session_cleanup_callback(self, ref):
        """Callback for session cleanup"""
        if ref in self._session_refs:
            self._session_refs.remove(ref)

    def __del__(self):
        """Ensure proper cleanup on object destruction"""
        self._cleanup_session()

    @contextmanager
    def managed_session(self, async_: bool = False):
        """Context manager for safe session handling"""
        old_session = self._websession
        try:
            self.init_web_session(async_)
            yield self._websession
        finally:
            self._cleanup_session()
            self._websession = old_session

    def _validate_url(self, url: str) -> str:
        """Validate and sanitize URL input"""
        if not url or not isinstance(url, str):
            raise ValueError("URL must be a non-empty string")

        # Basic URL validation
        if not url.startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")

        return url.strip()

    def _ensure_trailing_slash(self, url: str) -> str:
        """Efficiently ensure URL ends with slash"""
        return url if url.endswith('/') else f"{url}/"

    def build_end_point(self, links: Optional[Union[Dict, List]] = None, end_point_type: str = "map") -> 'APIg':
        """
        Build endpoint with improved error handling and performance

        :param links: Structure of links to build the endpoint
        :param end_point_type: Type of endpoint to construct
        :return: Self for method chaining
        """
        try:
            api_config = self.config.dikt.get("api", {})
            if "url" not in api_config:
                raise ConfigError("API URL not found in configuration")

            self.base_end_point = self._validate_url(api_config["url"])
            end_point = self.base_end_point

            if links is None:
                links = self.config.dikt.get("end_points", {})

            if isinstance(links, dict):
                end_point = self._build_from_dict(links, end_point)
            elif isinstance(links, list):
                end_point = self._build_from_list(links, end_point)
            else:
                raise ValueError("Links must be a dictionary or list")

            self.end_point = self._ensure_trailing_slash(end_point)

            # Load parameters safely
            api_params = api_config.get("parameters", {})
            self.parameters = condor.Instruct(api_params).load()

        except Exception as e:
            logma.error(f"Error building endpoint: {e}")
            raise APIError(f"Failed to build endpoint: {e}")

        return self

    def _build_from_dict(self, links: Dict, end_point: str) -> str:
        """Build endpoint from dictionary structure"""
        current_links = links

        while current_links:
            found_end = False

            for key, val in current_links.items():
                end_point = self._ensure_trailing_slash(end_point) + key

                if isinstance(val, dict):
                    if "|end|" in val:
                        self.map = val["|end|"].get("map", {})
                        found_end = True
                        break
                    current_links = val
                    break

            if found_end:
                break

        return end_point

    def _build_from_list(self, links: List, end_point: str) -> str:
        """Build endpoint from list structure"""
        end_points_config = self.config.dikt.get("end_points", {})

        for link in links:
            end_point = self._ensure_trailing_slash(end_point) + str(link)

            if isinstance(end_points_config, dict) and link in end_points_config:
                end_points_config = end_points_config[link]
                if isinstance(end_points_config, dict) and "|end|" in end_points_config:
                    self.map = end_points_config["|end|"].get("map", {})
                    break

        return end_point

    def get_end_point(self, params: Optional[Dict] = None) -> Optional[Any]:
        """
        Get data from endpoint with improved parameter handling

        :param params: Parameters for the endpoint
        :return: Response data
        """
        if self.end_point is None:
            self.build_end_point()

        if self.parameters is None:
            self.parameters = condor.Instruct({})

        # Use more reasonable default page size
        default_cfg = {"psize": self.DEFAULT_PAGE_SIZE}
        final_params = self.parameters.override(default_cfg).override(params or {}).dikt

        try:
            formatted_endpoint = self.end_point.format(**final_params)
            logma.info(f"Requesting endpoint: {formatted_endpoint}")
            return self._request(formatted_endpoint)
        except KeyError as e:
            logma.error(f"Missing parameter for endpoint formatting: {e}")
            raise APIError(f"Missing required parameter: {e}")

    def get_end_points_list(self) -> List[str]:
        """Get list of available endpoints with better error handling"""
        end_points = self.config.dikt.get("end_points")
        if not end_points:
            raise ConfigError("End points not defined in configuration")

        self.end_points = []  # Reset list

        for end_point in end_points:
            self._traverse_end_points(end_point, end_points[end_point])

        return self.end_points

    def _traverse_end_points(self, end_point: str, end_points: Dict) -> None:
        """Traverse endpoint structure recursively"""
        for key, val in end_points.items():
            logma.debug(f"Traversing key: {key}, value type: {type(val)}")

            if isinstance(val, dict):
                if key in {"|end|", "description"}:
                    # Clean endpoint string
                    cleaned_endpoint = end_point.replace("{", "").replace("}", "")
                    self.end_points.append(cleaned_endpoint)
                else:
                    self._traverse_end_points(f"{end_point}.{key}", val)

    def init_web_session(self, async_: bool = False) -> 'APIg':
        """
        Initialize web session with proper resource management

        :param async_: Whether to use async session
        :return: Self for method chaining
        """
        # Clean up existing session
        if self._websession:
            self._cleanup_session()

        # Create new session
        if async_:
            self.websession = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.DEFAULT_TIMEOUT)
            )
        else:
            self.websession = Session()

        # Set up headers
        self.headers = {}
        config_dict = self.config.dikt

        # Priority: api headers > web headers
        if "api" in config_dict and "headers" in config_dict["api"]:
            self.headers = config_dict["api"]["headers"].copy()
        elif "web" in config_dict and "headers" in config_dict["web"]:
            self.headers = config_dict["web"]["headers"].copy()

        # Add API key to headers if available
        if self._apikey:
            self.headers["Authorization"] = f"Bearer {self._apikey}"

        self.websession.headers.update(self.headers)
        return self

    def map_data_to_df(self, data: Optional[Dict]) -> Optional[Dict]:
        """
        Map data with improved memory management

        :param data: Input data to map
        :return: Flattened data dictionary
        """
        if data is None or self.map is None:
            return None

        flattened_data = {}

        for key, path in self.map.items():
            value = self._extract_nested_value(data, path)
            flattened_data[key] = value

        # Manage memory by limiting cache size
        if len(self.data) >= self._data_cache_size:
            # Remove oldest entries (simple FIFO)
            self.data = self.data[100:]  # Keep most recent entries

        self.data.append(flattened_data)
        return flattened_data

    def _extract_nested_value(self, data: Any, path: List) -> Any:
        """Safely extract nested value from data structure"""
        value = data

        try:
            for p in path:
                if value is None:
                    break

                if isinstance(value, list) and isinstance(p, int):
                    value = value[p] if 0 <= p < len(value) else None
                elif isinstance(value, dict):
                    value = value.get(p)
                else:
                    value = None
                    break
        except (KeyError, TypeError, IndexError) as e:
            logma.debug(f"Error extracting value at path {path}: {e}")
            value = None

        return value

    def page_end_point(self, spage: int = 0, step: int = 0,
                       params: Optional[Dict] = None) -> Generator[Any, None, None]:
        """
        Generator for paginated endpoint requests with better memory management

        :param spage: Starting page number
        :param step: Step size for pagination
        :param params: Additional parameters
        :return: Generator yielding page data
        """
        if self.parameters is None:
            self.parameters = condor.Instruct({})

        final_params = self.parameters.override(params or {}).dikt
        page = spage

        # Set pagination parameters
        final_params.update({
            "offset": step,
            "step": step
        })

        while True:
            final_params["page"] = page

            try:
                data = self.get_end_point(final_params)
                if data is None:
                    break

                yield data
                page += 1

                # Reset parameters for next iteration
                final_params.update({
                    "offset": step,
                    "step": step
                })

            except APIError as e:
                logma.error(f"Error in pagination at page {page}: {e}")
                break

    def request_graphql(self, query: str, variables: Optional[Dict] = None) -> Dict:
        """
        Send GraphQL request with improved error handling

        :param query: GraphQL query string
        :param variables: Optional variables for the query
        :return: JSON response data
        """
        if not query:
            raise ValueError("Query cannot be empty")

        headers = {"Content-Type": "application/json"}
        payload = {
            "query": query,
            "variables": variables or {}
        }

        try:
            if not self.base_end_point:
                raise APIError("Base endpoint not configured")

            response_data = self.request_post(self.base_end_point, payload, headers=headers)

            if isinstance(response_data, dict):
                if "errors" in response_data:
                    raise APIError(f"GraphQL Errors: {response_data['errors']}")
                return response_data.get("data", {})
            else:
                raise APIError("Invalid response format")

        except Exception as e:
            logma.error(f"GraphQL request failed: {e}")
            raise APIError(f"GraphQL request error: {e}")

    def request_post(self, url: str, body: Any, headers: Optional[Dict] = None,
                     timeout: int = DEFAULT_TIMEOUT) -> Optional[Dict]:
        """
        Send POST request with improved error handling and security

        :param url: URL to post to
        :param body: Request body
        :param headers: Optional headers
        :param timeout: Request timeout
        :return: JSON response or None
        """
        url = self._validate_url(url)

        if self.websession is None:
            self.init_web_session()

        try:
            response = self.websession.post(
                url,
                json=body,  # Direct body instead of wrapping
                headers=headers,
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logma.error(f"POST request failed: {url}. Error: {e}")
            return None

    def process_to_dataframe(self, response: Dict, key: str) -> DataFrame:
        """
        Convert API response to DataFrame with better error handling

        :param response: API response
        :param key: Key to extract data from
        :return: DataFrame
        """
        try:
            if not isinstance(response, dict):
                raise ValueError("Response must be a dictionary")

            data = response.get("data", {})
            if not isinstance(data, dict):
                raise ValueError("Response data must be a dictionary")

            target_data = data.get(key, [])
            if not isinstance(target_data, list):
                logma.warning(f"Expected list for key '{key}', got {type(target_data)}")
                target_data = []

            return DataFrame(target_data)

        except Exception as e:
            logma.error(f"Failed to process response into DataFrame: {e}")
            return DataFrame()

    def set_api_key(self, apikey: str) -> 'APIg':
        """Securely set API key with validation"""
        if not apikey or not isinstance(apikey, str):
            raise ValueError("API key must be a non-empty string")

        # Basic validation - adjust according to your API key format
        if len(apikey) < 10:
            logma.warning("API key seems too short - please verify")

        self._apikey = apikey
        return self

    def set_base_end_point(self, base_end_point: str) -> 'APIg':
        """Set base endpoint with validation"""
        self.base_end_point = self._validate_url(base_end_point)
        return self

    def _delete(self, url: str) -> Optional[Any]:
        """DELETE request with proper implementation"""
        url = self._validate_url(url)
        return self._request(url, method="DELETE")

    def _request(self, url: str, params: Optional[Dict] = None, cnt: int = 0,
                 maxtries: int = DEFAULT_MAX_RETRIES, async_: bool = False,
                 method: str = "GET", **kwargs) -> Optional[Any]:
        """
        Enhanced request method with improved retry logic and error handling

        :param url: URL to request
        :param params: Request parameters
        :param cnt: Current attempt number
        :param maxtries: Maximum retry attempts
        :param async_: Whether to use async request
        :param method: HTTP method
        :return: Response data or None
        """
        url = self._validate_url(url)
        params = params or {}

        if self.websession is None:
            self.init_web_session(async_)

        response = None

        while cnt < maxtries:
            try:
                logma.info(f"Attempt {cnt + 1}/{maxtries}: {method} {url}")

                # Make request based on method
                if method.upper() == "GET":
                    response = self.websession.get(url, params=params,
                                                   timeout=self.DEFAULT_TIMEOUT, **kwargs)
                elif method.upper() == "DELETE":
                    response = self.websession.delete(url, params=params,
                                                      timeout=self.DEFAULT_TIMEOUT, **kwargs)
                else:
                    raise ValueError(f"Unsupported HTTP method: {method}")

                response.raise_for_status()

                # Validate and parse response
                data = self._validate_response(response)

                if data == "SLOW":
                    wait_time = min(5 * (cnt + 1), 30)  # Cap wait time
                    logma.info(f"Throttled, waiting {wait_time}s...")
                    time.sleep(wait_time)
                elif data == "XSLOW":
                    wait_time = min(30 * (cnt + 1), 300)  # Cap wait time
                    logma.info(f"Severely throttled, waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    return data

            except requests.exceptions.HTTPError as e:
                if not response:
                    logma.error(f"HTTPError without response: {e}")
                    break

                status_code = response.status_code

                if status_code in self.FATAL_STATUS_CODES:
                    logma.error(f"Fatal error {status_code}: {e}")
                    break
                elif status_code in self.RETRY_STATUS_CODES:
                    wait_time = min(2 ** (cnt + 1), 60)  # Exponential backoff with cap
                    logma.warning(f"Retryable error {status_code}, waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    logma.error(f"Unhandled HTTP error {status_code}: {e}")
                    break

            except requests.exceptions.RequestException as e:
                logma.error(f"Request exception: {e}")

            cnt += 1

        logma.error(f"Max retries exceeded for URL: {url}")
        return None

    def _validate_response(self, response) -> Union[Any, str, None]:
        """
        Validate HTTP response with improved error handling

        :param response: HTTP response object
        :return: Parsed data, throttle indicator, or None
        """
        try:
            # Handle empty responses
            if not response.content:
                logma.warning("Received empty response")
                return None

            # Try to parse JSON
            data = response.json()

            # Check for error structures
            if isinstance(data, dict):
                # Check status errors
                if "status" in data:
                    status_info = data["status"]
                    error_code = status_info.get("errorcode") or status_info.get("error_code")

                    if error_code in {1008, 429}:  # Throttling errors
                        return "XSLOW"
                    elif error_code:
                        logma.error(f"API error code: {error_code}")
                        return None

                # Check general errors
                if "error" in data:
                    error_msg = data["error"]
                    logma.error(f"API error: {error_msg}")
                    return None

                # Check for rate limiting indicators
                if "rate_limit" in data or "rateLimit" in data:
                    return "SLOW"

                return data

            elif isinstance(data, list):
                return data
            else:
                logma.warning(f"Unexpected data type: {type(data)}")
                return data

        except json.JSONDecodeError as e:
            # Handle non-JSON responses
            content_type = response.headers.get('content-type', '').lower()

            if 'html' in content_type or '<html>' in response.text.lower():
                logma.warning("Received HTML response instead of JSON")
            else:
                logma.warning(f"JSON decode error: {e}. Response: {response.text[:200]}")

            return None

        except Exception as e:
            logma.error(f"Unexpected error validating response: {e}")
            return None

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||