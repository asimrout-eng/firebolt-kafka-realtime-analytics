import json
from kafka import KafkaProducer
import time

def produce_test_data_json(producer: KafkaProducer, topic_name, data_list, partition_id=None):
    """Produce JSON object test data to Kafka topic"""
    print(f"🚀 Sending {len(data_list)} messages to topic '{topic_name}'...")
    
    for i, record in enumerate(data_list, 1):
        json_row = json.dumps(record)
        producer.send(topic_name, json_row.encode("utf-8"), partition=partition_id)
        print(f"   ✅ Message {i}: {json_row}")
    
    producer.flush()
    print("🎉 All messages sent successfully!")

def main():
    print("🔗 Connecting to Kafka...")
    
    # Initialize producer
    producer = KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v: v if isinstance(v, bytes) else str(v).encode('utf-8')
    )
    
    print("✅ Connected to Kafka broker")
    
    # Your test data
    test_data = [
        {
            "order_id": 2,
            "name": "Bob\nby",
            "age": 25,
            "day": "2025-01-01",
            "geo": "POINT(1 2)",
        },
        {
            "order_id": 3,
            "name": "Charlie", 
            "age": 35,
            "day": None,
            "arr": ["d", "e", "f"],
            "geo": "POINT(2 2)",
            "extra_field": "extra_value",
        },
    ]
    
    # Produce test data
    produce_test_data_json(producer, "my-topic", test_data)
    
    producer.close()
    print("🔌 Producer connection closed")

if __name__ == "__main__":
    main()
