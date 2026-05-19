"""Log fetching tool for Argus.

This tool connects to Elasticsearch to retrieve logs for a specific application.
"""

from typing import List, Dict
from elasticsearch import Elasticsearch

class LogConnector:
    def __init__(
        self,
        host: str,
        port: int,
        username: str = None,
        password: str = None,
        scheme: str = "https",
        path_prefix: str = "",
    ):
        """
        Initialize the LogConnector with Elasticsearch connection details.

        Args:
            host (str): The Elasticsearch host.
            port (int): The Elasticsearch port.
            username (str, optional): Username for authentication.
            password (str, optional): Password for authentication.
            scheme (str, optional): Connection scheme (http or https).
            path_prefix (str, optional): URL path prefix for proxied Elasticsearch endpoints.
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        # Treat empty string as default https.
        self.scheme = scheme or "https"
        self.path_prefix = (path_prefix or "").lstrip("/")
        self.client = self._connect()

    def _connect(self):
        """
        Establish a connection to Elasticsearch.

        Returns:
            Elasticsearch: An Elasticsearch client instance.
        """
        host_config = {
            "host": self.host,
            "port": self.port,
            "scheme": self.scheme,
            "path_prefix": self.path_prefix,
        }
        if self.username and self.password:
            return Elasticsearch(
                hosts=[host_config],
                http_auth=(self.username, self.password)
            )
        return Elasticsearch(hosts=[host_config])

    def get_logs(self, index: str, query: dict):
        """
        Fetch logs from Elasticsearch based on the provided query.

        Args:
            index (str): The Elasticsearch index to query.
            query (dict): The query to execute.

        Returns:
            dict: The search results.
        """
        print("[DEBUG] Elasticsearch query:")
        import json as _json
        print(_json.dumps(query, indent=2))
        try:
            result = self.client.search(index=index, body=query)
            result_data = result.body if hasattr(result, "body") else result
            print("[DEBUG] Elasticsearch result:")
            hits_obj = result_data.get("hits", {})
            total = hits_obj.get("total")
            count = len(hits_obj.get("hits", []))
            print(_json.dumps({"total": total, "returned_hits": count}, indent=2))
            return result_data
        except Exception as e:
            meta = getattr(e, "meta", None)
            headers = getattr(meta, "headers", {}) if meta else {}
            if headers and headers.get("kbn-name"):
                print(
                    "[ERROR] ES_HOST appears to point to Kibana, not Elasticsearch. "
                    "Use the Elasticsearch API endpoint for ES_HOST."
                )
            print(f"[ERROR] Elasticsearch query failed: {e}")
            raise

    def fetch_frontend_errors(self, index: str, app_name: str, timeframe: str = "5m"):
        """
        Fetch frontend HTTP error codes and response times from Elasticsearch.

        Args:
            index (str): The Elasticsearch index to query.
            app_name (str): The application name to filter by.
            timeframe (str): The time range for the query (default: last 5 minutes).

        Returns:
            dict: The search results containing HTTP error codes and response times.
        """
        query = {
            "track_total_hits": True,
            "query": {
                "bool": {
                    "must": [
                        {"match": {"callType": "frontend_rest"}},
                        {"match": {"appName": app_name}},
                        {"range": {"@timestamp": {"gte": f"now-{timeframe}", "lt": "now"}}}
                    ]
                }
            },
            "size": 10000,
            "_source": ["@timestamp", "httpStatusCode", "requestDuration", "appName"]
        }
        return self.get_logs(index=index, query=query)