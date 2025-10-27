import couchdb
import redis
import json
import sys


sys.stdout.reconfigure(encoding='utf-8')

COUCHDB_URL = 'http://admin:12345@localhost:5984'
COUCHDB_DB = 'airpollution'
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
TEST_DOC_ID = '10002'

print("Script started...")
try:
    print("Connecting to CouchDB...")
    couch = couchdb.Server(COUCHDB_URL)
    db = couch[COUCHDB_DB]
    print("✅ Connected to CouchDB successfully!")
except Exception as e:
    print("❌ Failed to connect to CouchDB:", e)
    sys.exit()

try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    r.ping()
    print("✅ Connected to Redis successfully!\n")
except Exception as e:
    print("❌ Failed to connect to Redis:", e)
    sys.exit()


def get_document_with_cache(doc_id):
    cache_key = f"doc:{doc_id}"
    cached_doc = r.get(cache_key)

    if cached_doc:
        print(f"✅ Cache hit for {doc_id}")
        return json.loads(cached_doc)
    else:
        print(f"⚙️ Cache miss for {doc_id} — fetching from CouchDB...")
        doc = db[doc_id]
        r.set(cache_key, json.dumps(doc), ex=60) ### expires in 60 secs 
        print("💾 Stored in Redis cache.")
        return doc

#run test 
document = get_document_with_cache(TEST_DOC_ID)
print("\nFetched Document:")
print(json.dumps(document, indent=4, ensure_ascii=False))
