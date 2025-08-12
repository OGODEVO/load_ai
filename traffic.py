import random

def generate_traffic(num_requests):
    """Generate a list of simulated traffic data."""
    traffic = []
    for _ in range(num_requests):
        traffic.append({
            'ip': f'192.168.1.{random.randint(1, 254)}',
            'payload_size': random.randint(10, 1000),  # in KB
            'request_type': random.choice(['GET', 'POST', 'PUT', 'DELETE'])
        })
    return traffic
