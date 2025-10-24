import json
import random
import time
import uuid
from datetime import datetime, timedelta
from kafka import KafkaProducer
import os

# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
TOPIC = os.getenv('TOPIC', 'demo.events')
EVENTS_PER_SECOND = int(os.getenv('EVENTS_PER_SECOND', '5'))

# Sample data for realistic generation
COUNTRIES = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'India', 'Brazil', 'Mexico']
CITIES = ['New York', 'London', 'Berlin', 'Paris', 'Toronto', 'Sydney', 'Tokyo', 'Mumbai', 'São Paulo', 'Mexico City']
PRODUCTS = [
    {'id': 1, 'name': 'Wireless Headphones', 'category': 'Electronics', 'price': 99.99, 'brand': 'TechPro'},
    {'id': 2, 'name': 'Smart Watch', 'category': 'Electronics', 'price': 249.99, 'brand': 'FitTech'},
    {'id': 3, 'name': 'Coffee Maker', 'category': 'Home', 'price': 79.99, 'brand': 'BrewMaster'},
    {'id': 4, 'name': 'Running Shoes', 'category': 'Sports', 'price': 129.99, 'brand': 'SportMax'},
    {'id': 5, 'name': 'Laptop Bag', 'category': 'Accessories', 'price': 39.99, 'brand': 'CarryAll'},
    {'id': 6, 'name': 'Bluetooth Speaker', 'category': 'Electronics', 'price': 59.99, 'brand': 'SoundWave'},
    {'id': 7, 'name': 'Yoga Mat', 'category': 'Sports', 'price': 29.99, 'brand': 'FlexFit'},
    {'id': 8, 'name': 'Kitchen Knife Set', 'category': 'Home', 'price': 89.99, 'brand': 'ChefPro'},
]

PAGES = ['/home', '/products', '/product/1', '/product/2', '/cart', '/checkout', '/profile', '/search']
BROWSERS = ['Chrome', 'Firefox', 'Safari', 'Edge']
DEVICES = ['Desktop', 'Mobile', 'Tablet']
EVENT_TYPES = ['page_view', 'product_view', 'add_to_cart', 'purchase', 'search', 'login', 'signup']

def generate_realistic_event():
    """Generate realistic e-commerce event"""
    user_id = random.randint(1000, 9999)
    country = random.choice(COUNTRIES)
    product = random.choice(PRODUCTS)
    
    # Weight certain events to be more common
    event_weights = {
        'page_view': 40,
        'product_view': 25,
        'search': 15,
        'add_to_cart': 10,
        'login': 5,
        'purchase': 3,
        'signup': 2
    }
    
    event_type = random.choices(
        list(event_weights.keys()), 
        weights=list(event_weights.values())
    )[0]
    
    # Generate session ID (users have multiple events per session)
    session_id = f"sess_{user_id}_{random.randint(1, 5)}"
    
    event = {
        'event_id': random.randint(100000, 999999),
        'user_id': user_id,
        'event_type': event_type,
        'event_timestamp': datetime.now().isoformat(),
        'product_id': product['id'] if event_type in ['product_view', 'add_to_cart', 'purchase'] else None,
        'session_id': session_id,
        'page_url': random.choice(PAGES),
        'referrer': random.choice(['google.com', 'facebook.com', 'direct', 'email', 'twitter.com']),
        'device_type': random.choice(DEVICES),
        'browser': random.choice(BROWSERS),
        'country': country,
        'revenue': round(product['price'] * random.uniform(0.8, 1.2), 2) if event_type == 'purchase' else 0,
        'product_name': product['name'] if event_type in ['product_view', 'add_to_cart', 'purchase'] else None,
        'category': product['category'] if event_type in ['product_view', 'add_to_cart', 'purchase'] else None
    }
    
    return event

def main():
    # Create Kafka producer
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(','),
        value_serializer=lambda v: json.dumps(v).encode('utf-8'),
        key_serializer=lambda v: str(v).encode('utf-8') if v else None
    )
    
    print(f"🚀 Starting enhanced producer - {EVENTS_PER_SECOND} events/second")
    print(f"📨 Kafka: {KAFKA_BOOTSTRAP_SERVERS}")
    print(f"📊 Topic: {TOPIC}")
    
    event_count = 0
    
    try:
        while True:
            for _ in range(EVENTS_PER_SECOND):
                event = generate_realistic_event()
                
                # Use user_id as key for partitioning
                producer.send(
                    TOPIC,
                    key=event['user_id'],
                    value=event
                )
                
                event_count += 1
                if event_count % 100 == 0:
                    print(f"📊 Sent {event_count} events")
            
            time.sleep(1)  # Wait 1 second
            
    except KeyboardInterrupt:
        print("🛑 Stopping producer...")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        producer.close()

if __name__ == "__main__":
    main()
