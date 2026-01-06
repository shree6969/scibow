#!/bin/bash

echo "Setting up Science Bowl Quiz Database (MongoDB)"
echo "=============================================="
echo ""

read -p "MongoDB host (default: localhost): " DB_HOST
DB_HOST=${DB_HOST:-localhost}

read -p "MongoDB port (default: 27017): " DB_PORT
DB_PORT=${DB_PORT:-27017}

read -p "Database name (default: scibow): " DB_NAME
DB_NAME=${DB_NAME:-scibow}

read -p "Use authentication? (y/n, default: n): " USE_AUTH
USE_AUTH=${USE_AUTH:-n}

if [ "$USE_AUTH" = "y" ]; then
    read -p "MongoDB username: " DB_USER
    read -p "MongoDB password: " -s DB_PASSWORD
    echo ""
else
    DB_USER=""
    DB_PASSWORD=""
fi

echo ""
echo "Testing MongoDB connection..."

if command -v mongosh &> /dev/null; then
    if [ "$USE_AUTH" = "y" ]; then
        mongosh --host "$DB_HOST" --port "$DB_PORT" -u "$DB_USER" -p "$DB_PASSWORD" --authenticationDatabase admin --eval "db.adminCommand('ping')" > /dev/null 2>&1
    else
        mongosh --host "$DB_HOST" --port "$DB_PORT" --eval "db.adminCommand('ping')" > /dev/null 2>&1
    fi
elif command -v mongo &> /dev/null; then
    if [ "$USE_AUTH" = "y" ]; then
        mongo --host "$DB_HOST" --port "$DB_PORT" -u "$DB_USER" -p "$DB_PASSWORD" --authenticationDatabase admin --eval "db.adminCommand('ping')" > /dev/null 2>&1
    else
        mongo --host "$DB_HOST" --port "$DB_PORT" --eval "db.adminCommand('ping')" > /dev/null 2>&1
    fi
else
    echo "⚠ Warning: mongosh or mongo CLI not found. Please install MongoDB tools."
    echo "  macOS: brew install mongodb-community"
    echo "  Linux: sudo apt-get install mongodb-clients"
fi

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ MongoDB connection successful!"
    echo ""
    echo "Set these environment variables:"
    echo "  export DB_HOST=$DB_HOST"
    echo "  export DB_PORT=$DB_PORT"
    echo "  export DB_NAME=$DB_NAME"
    if [ "$USE_AUTH" = "y" ]; then
        echo "  export DB_USER=$DB_USER"
        echo "  export DB_PASSWORD=$DB_PASSWORD"
    fi
    echo ""
    echo "Then initialize database indexes:"
    echo "  cd backend && poetry run python -m backend.init_db"
else
    echo ""
    echo "✗ MongoDB connection failed."
    echo ""
    echo "Make sure:"
    echo "  1. MongoDB server is running"
    echo "    macOS: brew services start mongodb-community"
    echo "    Linux: sudo systemctl start mongod"
    echo "  2. MongoDB is accessible at $DB_HOST:$DB_PORT"
    if [ "$USE_AUTH" = "y" ]; then
        echo "  3. Username and password are correct"
    fi
    exit 1
fi
