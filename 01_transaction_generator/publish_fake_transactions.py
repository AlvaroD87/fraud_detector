import json
import logging
import random
import time
from datetime import datetime, timezone

from faker import Faker  # pyright: ignore[reportMissingImports]
from google.cloud import pubsub_v1

# Initialize Faker
fake = Faker()

# Configuration - Update with your GCP Project ID and Topic ID
PROJECT_ID = "portfolio-504111"
TOPIC_ID = "Transactions"

# Initialize Pub/Sub Publisher Client
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

user_ids = [f"usr_{fake.random_number(digits=4, fix_len=True)}"]

def generate_fake_transaction() -> dict:
    """Generates a fake transaction JSON payload with Epoch timestamp."""
    # Current time as epoch timestamp (integer seconds)
    epoch_timestamp = int(datetime.now(timezone.utc).timestamp())

    new_user_id = random.choice([True, False])
    user_id = f"usr_{fake.random_number(digits=4, fix_len=True)}" if new_user_id else random.choice(user_ids)

    return {
        "transaction_id": f"tx_{fake.random_number(digits=6, fix_len=True)}",
        "user_id": user_id,
        "amount": round(random.uniform(5.00, 2500.00), 2),
        "currency": random.choice(["USD", "EUR", "GBP", "CAD"]),
        "location": random.choice(["US", "CA", "UK", "DE", "FR"]),
        "timestamp": epoch_timestamp  # Unix Epoch Timestamp (e.g., 1784771400)
    }

def publish_messages(rate_per_sec: float = 50.0):
    """
    Publishes fake transaction messages to GCP Pub/Sub at a targeted rate.
    """
    delay = 1.0 / rate_per_sec
    logging.info(f"Starting fake transaction publisher to: {topic_path}")  # noqa: LOG015
    logging.info(f"Target throughput: {rate_per_sec} msg/sec. Press Ctrl+C to stop.\n")  # noqa: LOG015

    count = 0
    try:
        while True:
            # Generate payload
            transaction = generate_fake_transaction()
            
            # Serialize JSON to utf-8 encoded bytes
            data_bytes = json.dumps(transaction).encode("utf-8")
            
            # Publish asynchronously
            future = publisher.publish(topic_path, data=data_bytes)  # noqa: F841
            
            count += 1
            if count % 100 == 0:
                logging.info(f"[{datetime.now(tz=datetime.now().astimezone().tzinfo).strftime('%H:%M:%S')}] Published {count} messages... Last payload: {transaction}")  # noqa: LOG015
                
            time.sleep(delay)
            
    except KeyboardInterrupt:
        print(f"\nStopped by user. Total messages sent: {count}")


if __name__ == "__main__":
    logging.getLogger().setLevel(logging.INFO)
    # Adjust rate_per_sec to test different throughput levels (e.g., 50.0 for 50 msg/sec)
    publish_messages(rate_per_sec=2.0)