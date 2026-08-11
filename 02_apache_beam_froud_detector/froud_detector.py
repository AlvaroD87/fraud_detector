import argparse
import json
import logging

import apache_beam as beam  # pyright: ignore[reportMissingImports]
from apache_beam.options.pipeline_options import (  # pyright: ignore[reportMissingImports]
    PipelineOptions,
    SetupOptions,
    StandardOptions,
)
from apache_beam.transforms.window import (  # pyright: ignore[reportMissingImports]
    SlidingWindows,
)


class ParseAndTimestampDoFn(beam.DoFn):
    """
    Parses the incoming Pub/Sub message and attaches event timestamps for windowing.
    """
    def process(self, element):
        try:
            if isinstance(element, bytes):
                element = element.decode("utf-8")
            
            data = json.loads(element)
            user_id = data["user_id"]
            
            # Extract epoch timestamp (convert to seconds floating point)
            event_timestamp = float(data.get("timestamp", 0))
            
            # Emit (user_id, transaction_data) with event timestamp for windowing
            yield beam.window.TimestampedValue((user_id, data), event_timestamp)
            
        except Exception as e:  # noqa: BLE001
            logging.error(f"Error parsing message: {e} | Raw: {element}")  # noqa: LOG015
            yield None

class FroudDetectorFn(beam.DoFn):
    """
    Detects froud in the incoming Pub/Sub message.
    """
    def process(self, element):
        user_id, transactions = element
        tx_list = list(transactions)
        fraud_score = 0
        fraud_reasons = []
        d_locations = {
            "US": lambda usd : round(usd*915.49,0),
            "UK": lambda gbp : round(gbp*1236.74,0),
            "FR": lambda eur : round(eur*1054.52,0),
            "CL": lambda cl : cl
        }

        # Detect fraud for location of transactions in the window
        tx_locations = {tx["location"] for tx in tx_list} - {"CL"}
        if len(tx_locations) > 0:
            fraud_score += 0.3
            fraud_reasons.append("foreing_transactions")

        # Detect fraud for speed of transactions in the window
        if len(tx_list) > 5:
            fraud_score += 0.3
            fraud_reasons.append("too_many_transactions")
        
        # Detect fraud for amount of transactions in the window
        for tx in tx_list:
            tx["amount"] = d_locations[tx["location"]](tx["amount"])
            tx["currency"] = "CL"

        if sum(tx["amount"] for tx in tx_list) > 5000000:
            fraud_score += 0.3
            fraud_reasons.append("too_much_money")
        
        enriched_data = {
            "user_id": user_id,
            "froud_score": fraud_score,
            "froud_reasons": fraud_reasons,
            "transactions": [tx for tx in tx_list],
        }

        output_payload = json.dumps(enriched_data).encode("utf-8")
        
        yield output_payload

def run(argv=None):
    parser = argparse.ArgumentParser(description="Pub/Sub to Local Directory Beam Pipeline")
    parser.add_argument(
        "--input_subscription",
        required=True,
        help="Full input subscription path: projects/<PROJECT_ID>/subscriptions/<SUB_NAME>"
    )
    parser.add_argument(
        "--output_topic",
        required=True,
        help="Full output queue topic path: projects/<PROJECT_ID>/topics/<TOPIC_NAME>"
    )

    known_args, pipeline_args = parser.parse_known_args(argv)

    # Setup Beam Pipeline Options for GCP Dataflow Execution
    pipeline_options = PipelineOptions(pipeline_args)
    
    # Mandatory streaming mode flag
    standard_options = pipeline_options.view_as(StandardOptions)
    standard_options.streaming = True

    # Main session preservation for dependencies
    pipeline_options.view_as(SetupOptions).save_main_session = True

    logging.info(f"Starting Beam pipeline... Reading from {known_args.input_subscription}")  # noqa: LOG015
    
    with beam.Pipeline(options=pipeline_options) as p:
        (
            p
            # 1. Read real-time stream from GCP Pub/Sub Subscription
            | "ReadFromPubSub" >> beam.io.ReadFromPubSub(subscription=known_args.input_subscription)
            
            # 2. Parse JSON & attach Event Timestamps for windowing
            | "ParseAndTimestamp" >> beam.ParDo(ParseAndTimestampDoFn())

            # 3. Apply Sliding Window (e.g., look back 60s, evaluate every 10s)
            | "ApplySlidingWindow" >> beam.WindowInto(
                SlidingWindows(
                    size=60*5,
                    period=60*5,
                )
            )

            # 4. Group transactions by user_id within the window
            | "GroupByUser" >> beam.GroupByKey()

            # 5. Detect froud for each user within the window
            | "DetectFroud" >> beam.ParDo(FroudDetectorFn())
            
            # 6. Write the detected froud data for each user within the window to the output topic
            | "WriteToPubSub" >> beam.io.WriteToPubSub(topic=known_args.output_topic)
        )

if __name__ == "__main__":
    logging.getLogger().setLevel(logging.INFO)
    run()