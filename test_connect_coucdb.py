import couchdb
import sys
sys.stdout.reconfigure(encoding='utf-8')

print("Script started...")

print("Connecting to CouchDB...")

try:
    couch = couchdb.Server("http://admin:12345@127.0.0.1:5984/")

    print("Connection successful!")

    print("\nDatabases available:")
    print(list(couch))

    db = couch['airpollution']
    print("\nAccessing 'airpollution' database...")

    doc = db.get("10002")
    print("\nFetched document:")
    print(doc)

except Exception as e:
    print("Error connecting to CouchDB:", e)
