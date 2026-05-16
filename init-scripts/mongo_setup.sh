#!/bin/bash
# Wait for MongoDB to start
echo "Waiting for MongoDB to start..."
until mongosh --host mongodb --eval "print(\"waited for connection\")"; do
    sleep 2
done

echo "Initializing replica set..."
mongosh --host mongodb --eval 'rs.initiate({_id: "rs0", members: [{_id: 0, host: "mongodb:27017"}]})'

echo "MongoDB Replica Set initialized."
