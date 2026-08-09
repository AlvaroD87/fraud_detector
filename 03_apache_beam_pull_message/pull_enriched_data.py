import argparse
import json
import logging

import apache_beam as beam
import requests
from apache_beam.options.pipeline_options import (
    PipelineOptions,
    StandardOptions,
)


class HttpPostDoFn(beam.DoFn):
    """
    A DoFn that receives Pub/Sub messages and sends them via HTTP POST to an external endpoint.
    Initializes the HTTP Session inside setup() for efficient connection reuse across bundles.
    """
    def __init__(self, endpoint_url: str):
        self.endpoint_url = endpoint_url
        self.session = None

    def setup(self):
        """Runs once per worker thread when initializing the DoFn."""
        logging.info(f"[Setup] Initializing HTTP Session for endpoint: {self.endpoint_url}")  # noqa: LOG015
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def process(self, element: bytes):
        """Processes each Pub/Sub payload."""
        try:
            # Pub/Sub payloads arrive as bytes; decode to string
            payload_str = element.decode("utf-8")
            logging.info(f"[Processing] Received Pub/Sub message payload: {payload_str}")  # noqa: LOG015

            # Optionally validate/parse JSON payload
            try:
                json_payload = json.loads(payload_str)
            except json.JSONDecodeError:
                # If non-JSON string, pass raw payload in a json key
                json_payload = {"raw_payload": payload_str}

            # Send HTTP POST request to the API endpoint
            response = self.session.post(
                self.endpoint_url,
                json=json_payload,
                timeout=10
            )

            # Log execution result based on HTTP status code
            if response.status_code in (200, 201, 202):
                logging.info(f"[Success] POST to {self.endpoint_url} | Status: {response.status_code}")  # noqa: LOG015
                yield {"status": "success", "payload": json_payload, "code": response.status_code}
            else:
                logging.error(  # noqa: LOG015
                    f"[API Error] POST to {self.endpoint_url} failed | "
                    f"Status: {response.status_code} | Body: {response.text}"
                )
                yield {"status": "error", "payload": json_payload, "code": response.status_code}

        except requests.exceptions.RequestException as e:
            logging.exception(f"[Network Error] Failed to connect to endpoint {self.endpoint_url}: {e}")  # noqa: LOG015, TRY401
            yield {"status": "network_failure", "error": str(e)}
        except Exception as e:
            logging.exception(f"[Unexpected Error] Error processing element: {e}")  # noqa: LOG015, TRY401
            yield {"status": "error", "error": str(e)}

    def teardown(self):
        """Runs when worker shuts down."""
        if self.session:
            logging.info("[Teardown] Closing HTTP Session.")  # noqa: LOG015
            self.session.close()


def run_pipeline(subscription_path: str, endpoint_url: str, pipeline_args):
    # Set up logging format
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    logging.info("==================================================")  # noqa: LOG015
    logging.info("Starting Local Apache Beam Streaming Pipeline")  # noqa: LOG015
    logging.info(f"Subscription : {subscription_path}")  # noqa: LOG015
    logging.info(f"Target API   : {endpoint_url}")  # noqa: LOG015
    logging.info("==================================================")  # noqa: LOG015

    # Configure Apache Beam Pipeline Options for Local Streaming Execution
    pipeline_options = PipelineOptions(pipeline_args)
    
    # 1. Enable Streaming Mode (required for Pub/Sub subscriptions)
    pipeline_options.view_as(StandardOptions).streaming = True
    
    # 2. Use DirectRunner for local host execution
    pipeline_options.view_as(StandardOptions).runner = "DirectRunner"

    # Define the execution pipeline graph
    with beam.Pipeline(options=pipeline_options) as pipeline:
        (
            pipeline
            # Step 1: Read streaming messages from GCP Pub/Sub Subscription
            | "ReadFromPubSub" >> beam.io.ReadFromPubSub(subscription=subscription_path)
            
            # Step 3: Forward payload to HTTP Endpoint via custom DoFn
            | "SendToEndpoint" >> beam.ParDo(HttpPostDoFn(endpoint_url=endpoint_url))
            
            # Step 4: Log final status result of each request
            | "LogResult" >> beam.Map(
                lambda result: logging.info(f"[Step 2: Complete] Pipeline step result: {result}")  # noqa: LOG015
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stream GCP Pub/Sub messages to an HTTP endpoint.")
    parser.add_argument(
        "--subscription",
        required=True,
        help="GCP Pub/Sub Subscription ID path (e.g. projects/YOUR_PROJECT/subscriptions/YOUR_SUBSCRIPTION)"
    )
    parser.add_argument(
        "--endpoint",
        required=True,
        help="Target HTTP endpoint URL (e.g. http://localhost:8000/api/v1/transactions/)"
    )

    args, pipeline_args = parser.parse_known_args()

    run_pipeline(
        subscription_path=args.subscription,
        endpoint_url=args.endpoint,
        pipeline_args=pipeline_args,
    )