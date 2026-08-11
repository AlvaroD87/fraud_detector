import json
import logging
import random
import time
from datetime import datetime, timezone

from faker import Faker
from google.cloud import pubsub_v1

# Initialize Faker
fake = Faker()

# Configuration - Update with your GCP Project ID and Topic ID
PROJECT_ID = "portfolio-504111"
TOPIC_ID = "Transactions"

# Initialize Pub/Sub Publisher Client
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

if __name__ == "__main__":
    logging.getLogger().setLevel(logging.INFO)
    
    l_user_ids = [f"usr_{fake.random_number(digits=4, fix_len=True)}"]

    d_locations = {
        "US": {
            "currency": "USD",
            "transformator": lambda p : round(p/915.49,2)
        },
        "UK": {
            "currency": "GBP",
            "transformator": lambda p : round(p/1236.74,2)
        },
        "FR": {
            "currency": "EUR",
            "transformator": lambda p : round(p/1054.52,2)
        }
    }

    # Adjust rate_per_sec to test different throughput levels (e.g., 50.0 for 50 msg/sec)
    rate_per_sec = 2.0
    delay = 1.0 / rate_per_sec

    count = 0
    try:
        while True:
            # decide if the next transaction is a fraud
            b_fraud_transaction = random.random() < 0.4

            new_user = random.random() < 0.9

            if new_user:
                user_id = f"usr_{fake.random_number(digits=4, fix_len=True)}"
                while user_id in l_user_ids:
                    user_id = f"usr_{fake.random_number(digits=4, fix_len=True)}"
            else:
                user_id = random.choice(l_user_ids)
            
            d_type_of_froud = {
                "by_velocity": False,
                "by_amount": False,
                "by_location": False,
            }

            if b_fraud_transaction:
                while sum(d_type_of_froud.values()) == 0:
                    for key in d_type_of_froud:
                        d_type_of_froud[key] = random.random() < 0.5

            epoch_timestamp = int(datetime.now(timezone.utc).timestamp())

            # Design transaction(s)
            base_transaction = {
                "transaction_id": f"tx_{fake.random_number(digits=6, fix_len=True)}",
                "user_id": user_id,
                "amount": random.randint(1000, 500000),
                "currency": "CLP",
                "location": "CL",
                "timestamp": epoch_timestamp  # Unix Epoch Timestamp (e.g., 1784771400)
            }

            transactions = [base_transaction]

            if d_type_of_froud["by_velocity"]:
                amount_of_transtactions = random.randint(5, 10)
                delta_of_transactions = random.sample(range(60*2,60*5), k=amount_of_transtactions)

                for delta in delta_of_transactions:
                    transactions.append(
                        {
                            "transaction_id": f"tx_{fake.random_number(digits=6, fix_len=True)}",
                            "user_id": user_id,
                            "amount": random.randint(1000, 500000),
                            "currency": "CLP",
                            "location": "CL",
                            "timestamp": epoch_timestamp - delta
                        }
                    )

            if d_type_of_froud["by_amount"]:
                total = sum([t["amount"] for t in transactions])

                while total < 5000000:
                    transactions[random.randint(0,len(transactions)-1)]["amount"] += round(random.uniform(50000, 1000000), 2)
                    total = sum([t["amount"] for t in transactions])

            if d_type_of_froud["by_location"]:
                location = random.choice(list(d_locations.keys()))

                for t in transactions:
                    t["location"] = location
                    t["currency"] = d_locations[location]["currency"]
                    t["amount"] = d_locations[location]["transformator"](t["amount"])

            for t in transactions:
                # Serialize JSON to utf-8 encoded bytes
                data_bytes = json.dumps(t).encode("utf-8")
                
                # Publish asynchronously
                publisher.publish(topic_path, data=data_bytes)
                
                count += 1
                if count % 100 == 0:
                    logging.info(f"[{datetime.now(tz=datetime.now().astimezone().tzinfo).strftime('%H:%M:%S')}] Published {count} messages... Last payload: {t}")  # noqa: LOG015
                    
                time.sleep(delay)

    except KeyboardInterrupt:
            print(f"\nStopped by user. Total messages sent: {count}")
