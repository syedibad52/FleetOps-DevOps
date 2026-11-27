import os
import redis
import psycopg

cache = redis.Redis.from_url(os.getenv('REDIS_URL', 'redis://redis:6379/0'), decode_responses=True, socket_timeout=3, socket_connect_timeout=3)

def db():
    return psycopg.connect(host=os.getenv('POSTGRES_HOST','postgres'), dbname='fleetops', user='fleetops', password=os.environ['POSTGRES_PASSWORD'], connect_timeout=3)
