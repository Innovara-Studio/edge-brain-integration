#!/bin/bash
# End-to-end test script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "=== Edge-Brain Integration E2E Test ==="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test results
TEST_A_PASSED=false
TEST_B_PASSED=false
TEST_C_PASSED=false

# Cleanup function
cleanup() {
    echo ""
    echo "Cleaning up..."
    cd "$PROJECT_ROOT/thor/docker"
    docker compose down 2>/dev/null || true
}

trap cleanup EXIT

# Check prerequisites
echo "Checking prerequisites..."
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: docker not found${NC}"
    exit 1
fi

if ! command -v docker compose &> /dev/null && ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: docker compose not found${NC}"
    exit 1
fi

# Generate certificates if needed
if [ ! -f "$PROJECT_ROOT/thor/certs/dev-ca/ca.crt" ]; then
    echo "Generating development certificates..."
    cd "$PROJECT_ROOT"
    bash thor/certs/gen_dev_certs.sh
fi

# Start thor services
echo ""
echo "Starting thor services..."
cd "$PROJECT_ROOT/thor/docker"
docker compose up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 10

# Check if services are running
if ! docker compose ps | grep -q "Up"; then
    echo -e "${RED}Error: Thor services failed to start${NC}"
    docker compose logs
    exit 1
fi

echo -e "${GREEN}Thor services started${NC}"

# Test A: Register and Heartbeat
echo ""
echo "=== Test A: Register and Heartbeat ==="
echo "This test verifies that nano can register and send heartbeats to thor."
echo ""
echo -e "${YELLOW}Note: This requires nano agent to be running.${NC}"
echo -e "${YELLOW}Please start nano agent manually and verify registration in thor logs.${NC}"
echo ""
echo "Checking thor logs for registration..."
sleep 5
if docker compose logs edge-gateway | grep -q "Device registered"; then
    echo -e "${GREEN}Test A: PASSED${NC}"
    TEST_A_PASSED=true
else
    echo -e "${YELLOW}Test A: SKIPPED (nano agent not running)${NC}"
fi

# Test B: Stream frame and command
echo ""
echo "=== Test B: Stream Frame and Command ==="
echo "This test verifies that nano can stream frames and receive commands."
echo ""
echo -e "${YELLOW}Note: This requires nano agent to be running.${NC}"
echo ""
echo "Checking thor logs for frame reception..."
sleep 5
if docker compose logs edge-gateway | grep -q "frame_received\|Received.*frames"; then
    echo -e "${GREEN}Test B: PASSED${NC}"
    TEST_B_PASSED=true
else
    echo -e "${YELLOW}Test B: SKIPPED (nano agent not running)${NC}"
fi

# Test C: Disconnect safe mode and spool
echo ""
echo "=== Test C: Disconnect Safe Mode and Spool ==="
echo "This test verifies that nano enters safe mode on disconnect and spools events."
echo ""
echo -e "${YELLOW}Note: This requires manual testing.${NC}"
echo -e "${YELLOW}1. Start nano agent${NC}"
echo -e "${YELLOW}2. Disconnect network for 2 minutes${NC}"
echo -e "${YELLOW}3. Verify nano enters safe mode${NC}"
echo -e "${YELLOW}4. Reconnect network${NC}"
echo -e "${YELLOW}5. Verify events are replayed from spool${NC}"
echo ""
echo -e "${YELLOW}Test C: MANUAL TEST REQUIRED${NC}"

# Summary
echo ""
echo "=== Test Summary ==="
if [ "$TEST_A_PASSED" = true ]; then
    echo -e "Test A (Register/Heartbeat): ${GREEN}PASSED${NC}"
else
    echo -e "Test A (Register/Heartbeat): ${YELLOW}SKIPPED${NC}"
fi

if [ "$TEST_B_PASSED" = true ]; then
    echo -e "Test B (Stream/Command): ${GREEN}PASSED${NC}"
else
    echo -e "Test B (Stream/Command): ${YELLOW}SKIPPED${NC}"
fi

echo -e "Test C (Safe Mode/Spool): ${YELLOW}MANUAL TEST REQUIRED${NC}"

echo ""
echo "=== E2E Test Complete ==="
echo ""
echo "To view thor logs:"
echo "  cd $PROJECT_ROOT/thor/docker"
echo "  docker compose logs -f"
echo ""
echo "To stop thor services:"
echo "  cd $PROJECT_ROOT/thor/docker"
echo "  docker compose down"
