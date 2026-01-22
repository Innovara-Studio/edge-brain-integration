#!/bin/bash
# Generate development certificates for mTLS

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CA_DIR="$SCRIPT_DIR/dev-ca"
THOR_CERTS_DIR="$SCRIPT_DIR/../docker/mosquitto/certs"
NANO_CERTS_DIR="$SCRIPT_DIR/../../nano/certs"

# Create directories
mkdir -p "$CA_DIR"
mkdir -p "$THOR_CERTS_DIR"
mkdir -p "$NANO_CERTS_DIR"

echo "Generating development certificates..."

# Generate CA private key
openssl genrsa -out "$CA_DIR/ca.key" 4096

# Generate CA certificate
openssl req -new -x509 -days 3650 -key "$CA_DIR/ca.key" -out "$CA_DIR/ca.crt" \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=Dev-CA"

# Generate thor server private key
openssl genrsa -out "$CA_DIR/thor.key" 4096

# Generate thor server certificate request
openssl req -new -key "$CA_DIR/thor.key" -out "$CA_DIR/thor.csr" \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=thor"

# Sign thor server certificate
openssl x509 -req -days 365 -in "$CA_DIR/thor.csr" -CA "$CA_DIR/ca.crt" \
    -CAkey "$CA_DIR/ca.key" -CAcreateserial -out "$CA_DIR/thor.crt"

# Generate nano client private key
openssl genrsa -out "$CA_DIR/nano.key" 4096

# Generate nano client certificate request
openssl req -new -key "$CA_DIR/nano.key" -out "$CA_DIR/nano.csr" \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=nano-001"

# Sign nano client certificate
openssl x509 -req -days 365 -in "$CA_DIR/nano.csr" -CA "$CA_DIR/ca.crt" \
    -CAkey "$CA_DIR/ca.key" -CAcreateserial -out "$CA_DIR/nano.crt"

# Generate mosquitto server certificate (for MQTT TLS)
openssl genrsa -out "$CA_DIR/mosquitto.key" 4096
openssl req -new -key "$CA_DIR/mosquitto.key" -out "$CA_DIR/mosquitto.csr" \
    -subj "/C=TW/ST=Dev/L=Dev/O=EdgeBrain/CN=mosquitto"
openssl x509 -req -days 365 -in "$CA_DIR/mosquitto.csr" -CA "$CA_DIR/ca.crt" \
    -CAkey "$CA_DIR/ca.key" -CAcreateserial -out "$CA_DIR/mosquitto.crt"

# Copy certificates to appropriate locations
echo "Copying certificates..."

# Copy CA cert
cp "$CA_DIR/ca.crt" "$THOR_CERTS_DIR/ca.crt"
cp "$CA_DIR/ca.crt" "$NANO_CERTS_DIR/ca.crt"

# Copy thor certificates
cp "$CA_DIR/thor.crt" "$THOR_CERTS_DIR/thor.crt"
cp "$CA_DIR/thor.key" "$THOR_CERTS_DIR/thor.key"

# Copy nano certificates
cp "$CA_DIR/nano.crt" "$NANO_CERTS_DIR/nano.crt"
cp "$CA_DIR/nano.key" "$NANO_CERTS_DIR/nano.key"

# Copy mosquitto certificates
cp "$CA_DIR/mosquitto.crt" "$THOR_CERTS_DIR/mosquitto.crt"
cp "$CA_DIR/mosquitto.key" "$THOR_CERTS_DIR/mosquitto.key"
cp "$CA_DIR/ca.crt" "$THOR_CERTS_DIR/ca.crt"

# Set permissions (important for security)
chmod 600 "$CA_DIR"/*.key
chmod 600 "$THOR_CERTS_DIR"/*.key
chmod 600 "$NANO_CERTS_DIR"/*.key
chmod 644 "$CA_DIR"/*.crt
chmod 644 "$THOR_CERTS_DIR"/*.crt
chmod 644 "$NANO_CERTS_DIR"/*.crt

echo "Certificates generated successfully!"
echo ""
echo "CA certificate: $CA_DIR/ca.crt"
echo "Thor server cert: $THOR_CERTS_DIR/thor.crt"
echo "Thor server key: $THOR_CERTS_DIR/thor.key"
echo "Nano client cert: $NANO_CERTS_DIR/nano.crt"
echo "Nano client key: $NANO_CERTS_DIR/nano.key"
echo "Mosquitto cert: $THOR_CERTS_DIR/mosquitto.crt"
echo "Mosquitto key: $THOR_CERTS_DIR/mosquitto.key"
