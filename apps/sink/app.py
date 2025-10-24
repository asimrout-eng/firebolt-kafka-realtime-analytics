import json
import time
import requests
import os
from kafka import KafkaConsumer
from datetime import datetime

# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
TOPIC = os.getenv('TOPIC', 'demo.events')
FIREBOLT_CORE_URL = os.getenv('FIREBOLT_CORE_URL', 'http://localhost:3473')
FIREBOLT_DB = os.getenv('FIREBOLT_DB', 'demo_db')
FIREBOLT_TABLE = os.getenv('FIREBOLT_TABLE', 'demo_events')

def insert_to_firebolt(events_batch):
    """Insert batch of events to Firebolt"""
    if not events_batch:
        return
    
    # Build INSERT statement with all the rich fields
    values = []
    for event in events_batch:
        # Extract all fields with proper NULL handling
        event_id = event.get('event_id', 0)
        user_id = event.get('user_id', 0) 
        event_type = event.get('event_type', 'unknown')
        event_timestamp = event.get('event_timestamp', datetime.now().isoformat())
        country = event.get('country', '')
        city = event.get('city', '')
        product_id = event.get('product_id') or 'NULL'
        product_name = event.get('product_name', '')
        category = event.get('category', '')
        revenue = event.get('revenue', 0)
        device_type = event.get('device_type', '')
        browser = event.get('browser', '')
        session_id = event.get('session_id', '')
        page_url = event.get('page_url', '')
        referrer = event.get('referrer', '')
        
        # Format values properly for SQL
        values.append(f"({event_id}, {user_id}, '{event_type}', '{event_timestamp}', "
                     f"'{country}', '{city}', {product_id}, '{product_name}', '{category}', "
                     f"{revenue}, '{device_type}', '{browser}', '{session_id}', '{page_url}', '{referrer}')")
    
    values_str = ',\n  '.join(values)
    
    sql = f"""
    INSERT INTO {FIREBOLT_TABLE} (
      event_id, user_id, event_type, event_timestamp, country, city,
      product_id, product_name, category, revenue, device_type,
      browser, session_id, page_url, referrer
    ) VALUES 
      {values_str}
    """
    
    try:
        response = requests.post(
            f"{FIREBOLT_CORE_URL}?database={FIREBOLT_DB}",
            data=sql,
            headers={"Content-Type": "application/sql"},
            timeout=30
        )
        
        if response.status_code == 200:
            print(f"✅ Inserted {len(events_batch)} events into Firebolt")
            return True
        else:
            print(f"❌ Firebolt insert failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error inserting to Firebolt: {e}")
        return False

def main():
    print(f"🚀 Starting enhanced sink")
    print(f"📨 Kafka: {KAFKA_BOOTSTRAP_SERVERS}")
    print(f"📊 Topic: {TOPIC}")
    print(f"💾 Firebolt: {FIREBOLT_CORE_URL}")
    
    # Create Kafka consumer
    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(','),
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset='earliest',
        group_id='firebolt-sink'
    )
    
    events_batch = []
    batch_size = 10
    last_insert_time = time.time()
    
    try:
        for message in consumer:
            event = message.value
            events_batch.append(event)
            
            print(f"📨 Consumed event: {event.get('event_type', 'unknown')} from user {event.get('user_id', 0)}")
            
            # Insert batch when full or after timeout
            if len(events_batch) >= batch_size or (time.time() - last_insert_time) > 5:
                if insert_to_firebolt(events_batch):
                    events_batch = []
                    last_insert_time = time.time()
                else:
                    print("⚠️ Insert failed, retrying...")
                    time.sleep(2)
                    
    except KeyboardInterrupt:
        print("🛑 Stopping sink...")
    except Exception as e:
        print(f"❌ Consumer error: {e}")
        time.sleep(5)  # Wait before restart

if __name__ == "__main__":
    main()
