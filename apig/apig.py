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

import aiohttp
import requests
from requests import get, Request, Session

# ======================================3rd Party Library Modules=====================================================||
from pandas import DataFrame

# ======================================Solutions Brewer Library Modules==============================================||
from condor import condor
from ogma.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(abspath(here), '_data_', 'apig.yaml')  # ||use default configuration

class APIg:
    """APIg """
    def __init__(self, service, cfg=None, apikey=None):
        """ """
        self.config = condor.Instruct(pxcfg).override(cfg)
        self.apikey = None
        if apikey is not None:
            self.set_api_key(apikey)
        self.all_stones = None
        self.active_stones = None
        #self.init_data_sources()
        self.base_end_point = None
        self.data = []
        self.map = None
        self.parameters = None
        self.headers = None
        self.end_point = None
        self.end_points = []
        self.service = service
        self.store = {}
        self.links = None
        self.df = None
        self.websession = None


    def build_end_point(self, links=None, end_point_type: str = "map"):
        """
            :param links: Optional parameter specifying the structure of links to build the endpoint. It can be a dictionary
                or a list. If not provided, it defaults to the `end_points` defined in the configuration.
            :param end_point_type: A string specifying the type of endpoint to be constructed. Defaults to "map".
            :return: Returns the instance of the object with constructed endpoint, parameters, and other related attributes
                updated.
            """
        self.base_end_point = self.config.dikt["api"]["url"]
        end_point = self.base_end_point
        if links is None:
            links = self.config.dikt["end_points"]
        lock = True
        if isinstance(links, dict):
            while True:
                if links == {}:
                    break
                for key, val in links.items():
                    if end_point[len(end_point) - 1] != "/":
                        end_point = f"{end_point}/"
                    end_point = f"{end_point}{key}"
                    if isinstance(val, dict):
                        if "|end|" in val.keys():
                            lock = False
                            self.map = val["|end|"]["map"]
                            break
                        links = val
                if lock is False:
                    break
        elif isinstance(links, list):
            end_points = self.config.dikt["end_points"]
            for link in links:
                if end_point[len(end_point) - 1] != "/":
                    end_point = f"{end_point}/"
                end_point = f"{end_point}{link}"
                end_points = end_points[link]
                if isinstance(end_points, dict):
                    if "|end|" in end_points.keys():
                        self.map = end_points["|end|"]["map"]
        self.end_point = end_point
        if end_point[len(end_point) - 1] != "/":
            self.end_point = f"{end_point}/"
        self.parameters = condor.Instruct(self.config.dikt["api"]["parameters"]).load()
        return self


    def get_end_point(self, params: dict = None):
        """
            :param params: A dictionary of parameters to be used for constructing the endpoint. Defaults to None.
            :return: The response data obtained from the constructed endpoint after making the request.
            """
        if self.end_point is None:
            self.build_end_point()
        end_point = self.end_point
        cfg = {"psize": 100000}
        params = self.parameters.override(cfg).override(params).dikt
        end_point = end_point.format(**params)
        logma.info(f"End Point {end_point}")
        data = self._request(end_point)
        return data

    def get_end_points_list(self):
        """"""
        end_points = self.config.dikt.get("end_points", None)
        if end_points is None:
            raise Exception(f"End Points Not Defined")
        for end_point in end_points:
            self.traverse_end_points(end_point, end_points[end_point])
        return self.end_points

    def traverse_end_points(self, end_point, end_points):
        """"""
        logma.info(f"Traverse End Points {end_points}")
        for key, val in end_points.items():
            logma.info(f"Traverse Key {key} Val {val}")
            if isinstance(val, dict):
                if key in ["|end|", "description"]:
                    end_point = end_point.replace("{", "").replace("}", "")
                    self.end_points.append(end_point)
                else:
                    end_point += f".{key}"


    def init_web_session(self, async_=False):
        """
            Initializes a web session for the application and sets relevant headers for requests.

            If the configuration object contains headers in the 'api' section, they are set as headers
            for the session. If no headers are found in the 'api' section, the method checks the 'web'
            section for headers and applies them. The headers are then updated to the session.

            :return: Self-reference to allow method chaining.
            """
        if async_:
            self.websession = aiohttp.ClientSession()
        else:
            self.websession = Session()  # ||
        self.headers = {}
        if "api" in self.config.dikt.keys():
            if "headers" in self.config.dikt["api"].keys():
                self.headers = self.config.dikt["api"]["headers"]  # ||changed this from web to api
        if "web" in self.config.dikt.keys() and self.headers == {}:
            if "headers" in self.config.dikt["web"].keys():
                self.headers = self.config.dikt["web"]["headers"]
        self.websession.headers.update(self.headers)  # ||
        return self


    def map_data_to_df(self, data):
        """
            :param data: Input data that needs to be mapped to a flattened structure. Expected to be a dictionary or a
                compatible format that supports traversal via keys and indices.
            :return: A flattened dictionary containing key-value pairs derived based on the mapping instructions.
                Returns None if the input data is None.
            """
        if data is None:
            return None
        flattened_data = {}
        for key, path in self.map.items():
            value = data
            try:
                # Traverse the specified path to extract the target value
                for p in path:
                    if value is None:
                        break
                    # Handle list indices in the path
                    if isinstance(value, list) and isinstance(p, int):
                        value = value[p]
                    else:
                        value = value.get(p)
            except (KeyError, TypeError, IndexError):
                # Handle cases where the path is invalid or missing
                value = None
            flattened_data[key] = value
        self.data.append(flattened_data)
        return flattened_data


    def page_end_point(self, spage: int = 0, step: int = 0, params: dict = {}):
        """
            :param spage: The starting page number from which to begin iteration. Defaults to 0.
            :param step: The step size or number of items to fetch per page. Defaults to 0.
            :param params: Dictionary of additional parameters to override default values.
            :return: A generator that yields data retrieved from an endpoint, page by page, based on the specified
                parameters until no more data is available.
            """
        params = self.parameters.override(params).dikt
        page = spage
        params["offset"] = step
        params["step"] = step
        while True:
            params["page"] = page
            data = self.get_end_point(params)
            yield data
            page += 1
            params["offset"] = step
            params["step"] = step
        yield None

    def request_graphql(self, query: str, variables: dict = None) -> dict:
        """
            Send a GraphQL request to the Polymarket API.

            :param query: The GraphQL query string.
            :param variables: Optional variables for the query.
            :return: The JSON response from the API or an error message.
            """
        headers = {"Content-Type": "application/json"}
        payload = {"query": query, "variables": variables}

        try:
            response = self.request_post(self.base_end_point, payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            if "errors" in data:
                raise Exception(f"GraphQL Errors: {data['errors']}")
            return data["data"]
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error: {e}")



    def request_post(self, url, body, headers=None, timeout=30):
        """
            Sends a POST request with the given payload.
            """
        try:
            response = self.websession.post(url, json={"query": body}, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logma.error(f"POST request failed: {url}. Error: {e}")
            return None

    def request_rss(self):
        """"""

    def process_to_dataframe(self, response, key):
        """
            Converts API JSON response into a structured DataFrame.
            """
        try:
            data = response["data"].get(key, [])
            return DataFrame(data)
        except (KeyError, TypeError) as e:
            logma.error(f"Failed to process response into DataFrame: {e}")
            return DataFrame()


    def set_api_key(self, apikey):
        """"""
        self.apikey = apikey
        return self


    def set_base_end_point(self, base_end_point):
        """"""
        self.base_end_point = base_end_point
        return self


    def _delete(self, url):
        """"""  # TODO fix this method
        return self._request(url, method="DELETE")


    def _request(self, url: str, params=None, cnt: int = 0, maxtries: int = 10, async_=False, **kwargs):
        """
            Requests a URL with retry logic for handling common HTTP issues and rate limiting.

            :param url: The URL to send the HTTP GET request to.
            :type url: str
            :param cnt: The current attempt number, starting from 0. Defaults to 0.
            :type cnt: int
            :param maxtries: The maximum number of retry attempts allowed. Defaults to 10.
            :type maxtries: int
            :return: Returns parsed data if the request succeeds and is validated. Returns None if all retries fail.
            :rtype: Any or None
            """
        if params is None:
            params = {}
        if self.websession is None:
            self.init_web_session(async_)
        response = None
        while cnt < maxtries:
            try:
                logma.info(f"Attempt {cnt + 1}/{maxtries}: Requesting {url}")
                response = self.websession.get(url, params=params, timeout=30)
                response.raise_for_status()  # Raise an error for HTTP codes >= 400

                # Validate/parse response content
                data = self._validate(response)
                if data == "SLOW":
                    logma.info(f"Throttled, retrying after delay...")
                    time.sleep(5 * (cnt + 1))
                elif data == "XSLOW":
                    logma.info(f"Excessive throttling, retrying after extended delay...")
                    time.sleep(30 * (cnt + 1))
                else:
                    return data
            except requests.exceptions.HTTPError as e:
                # Handle specific HTTP errors
                if response is None:
                    logma.error(f"HTTPError: {e}")
                    break
                if response.status_code == 429:  # Too many requests
                    logma.warning(f"429 Too Many Requests: Retrying...")
                    time.sleep(2 ** (cnt + 1))
                elif response.status_code in {401, 403}:  # Unauthorized/Forbidden
                    logma.error(f"Access Denied: {response.status_code}")
                    break
                elif response.status_code >= 500:  # Server errors
                    logma.error(f"Server Issue: {response.status_code}. Retrying...")
                    time.sleep(2 ** (cnt + 1))
                else:
                    logma.error(f"Unhandled HTTPError: {e}")
                    break
            except requests.exceptions.RequestException as e:
                # Handle all other request exceptions
                logma.error(f"RequestException: {e}")
            cnt += 1

        logma.error(f"Max retries exceeded for URL: {url}")
        return None


    def _validate(self, response):
        """
            :param response: The response object from an HTTP request which is expected to contain JSON data.
            :return: Parsed JSON data if successful, "XSLOW" for transient errors, or None for non-JSON or error responses.
            """
        try:
            # Try to parse JSON
            data = response.json()

            # Check for common error structures
            if isinstance(data, dict):
                if "status" in data:
                    error_code = data["status"].get("errorcode") or data["status"].get("error_code")
                    if error_code in (1008, 429):  # Transient errors
                        return "XSLOW"
                if "error" in data:
                    logma.error("API returned an error: %s", data["error"])
                    return None
                return data
            elif isinstance(data, list):
                return data
        except json.JSONDecodeError:
            # Fallback for non-JSON responses (e.g., HTML error pages)
            if "<html>" in response.text.lower():
                logma.warning("Received HTML response instead of JSON.")
            else:
                logma.warning(f"Unexpected response format: {response.text[:200]}")
            return None
        return None

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
