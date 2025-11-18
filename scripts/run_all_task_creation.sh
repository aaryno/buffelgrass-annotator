#!/bin/bash
set -e

# Configuration
VM_NAME="cvat-annotation-vm"
ZONE="us-west1-b"
GCLOUD_CONFIG="asdm"

echo "=========================================="
echo "Creating All Remaining CVAT Tasks on VM"
echo "=========================================="
echo ""

# Check if VM is running
echo "🔍 Checking VM status..."
VM_STATUS=$(gcloud --configuration=$GCLOUD_CONFIG compute instances describe $VM_NAME --zone=$ZONE --format="value(status)")

if [ "$VM_STATUS" != "RUNNING" ]; then
    echo "❌ VM is not running (status: $VM_STATUS)"
    echo "   Start the VM with: make cvat-vm-start"
    exit 1
fi

echo "✅ VM is running"
echo ""

# Copy script to VM
echo "📤 Copying script to VM..."
gcloud --configuration=$GCLOUD_CONFIG compute scp \
    scripts/create_all_remaining_tasks.py \
    $VM_NAME:/tmp/create_all_remaining_tasks.py \
    --zone=$ZONE

echo "✅ Script copied to VM"
echo ""

# Run the script on VM
echo "=========================================="
echo "Running task creation on VM..."
echo "This will take approximately 10-15 minutes"
echo "=========================================="
echo ""

gcloud --configuration=$GCLOUD_CONFIG compute ssh $VM_NAME --zone=$ZONE --command "
set -e

# Ensure cvat-sdk is installed
if ! python3 -c 'import cvat_sdk' 2>/dev/null; then
    echo '📦 Installing cvat-sdk v2.20.0...'
    pip3 install --user cvat-sdk==2.20.0
    echo ''
fi

# Run the task creation script
python3 /tmp/create_all_remaining_tasks.py
"

echo ""
echo "=========================================="
echo "Done!"
echo "=========================================="
echo ""
echo "Check tasks at: http://35.203.139.174:8080/tasks"

