# src/jira_client.py
import time
import logging
import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from urllib.parse import urljoin

logger = logging.getLogger(__name__)
BASE = "https://issues.apache.org/jira/"
API_SEARCH = "rest/api/2/search"

class JiraClient:
    def __init__(self, session=None, rate_limit_sleep=1.0, max_retries=5, timeout=30):
        self.session = session or requests.Session()
        self.rate_limit_sleep = rate_limit_sleep
        self.max_retries = max_retries
        self.timeout = timeout

    def _build_search_url(self):
        return urljoin(BASE, API_SEARCH)

    @retry(
        stop=stop_after_attempt(8),  # Increased from 5 to 8 attempts
        wait=wait_exponential(multiplier=2, min=2, max=60),  # More aggressive backoff
        retry=retry_if_exception_type((
            requests.exceptions.RequestException,
            requests.exceptions.ReadTimeout,
            requests.exceptions.ConnectTimeout,
            requests.exceptions.ConnectionError
        ))
    )
    def search_issues(self, jql, start_at=0, max_results=50, fields=None):
        url = self._build_search_url()
        params = {
            "jql": jql,
            "startAt": start_at,
            "maxResults": min(max_results, 50),  # Ensure we don't request too many at once
        }
        if fields:
            params['fields'] = ','.join(fields)

        logger.info("Requesting issues startAt=%s, maxResults=%s", start_at, params['maxResults'])
        
        try:
            # Increased timeout to 60 seconds and added connect timeout
            resp = self.session.get(
                url, 
                params=params, 
                timeout=(10, 60)  # 10s connect, 60s read timeout
            )

            if resp.status_code == 429:
                ra = int(resp.headers.get('Retry-After', '10'))
                logger.warning("Rate limited. Waiting %s seconds...", ra)
                time.sleep(ra)
                raise requests.exceptions.RetryError(f"Rate limited, retrying after {ra}s")

            if resp.status_code >= 500:
                logger.warning("Server error %s: %s", resp.status_code, resp.text[:200])
                resp.raise_for_status()

            resp.raise_for_status()
            return resp.json()
            
        except requests.exceptions.SSLError as e:
            logger.warning("SSL Error: %s", str(e))
            # Add a delay before retrying SSL errors
            time.sleep(5)
            raise
            
        except requests.exceptions.Timeout as e:
            logger.warning("Request timed out: %s", str(e))
            raise
            
        except requests.exceptions.RequestException as e:
            logger.warning("Request failed: %s", str(e))
            raise
