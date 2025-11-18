#!/bin/bash
# Recreate all CVAT user accounts after VM rebuild
set -e

ZONE="us-west1-b"
VM_NAME="cvat-annotation-vm"

echo "🔐 Recreating CVAT User Accounts"
echo "================================="
echo ""
echo "This will recreate all user accounts that were lost during VM rebuild."
echo ""

# SSH into VM and create users
gcloud --configuration=asdm compute ssh "$VM_NAME" --zone="$ZONE" << 'ENDSSH'

# Check if CVAT is running
if ! docker ps | grep -q cvat_server; then
    echo "❌ CVAT is not running. Starting it now..."
    cd /mnt/cvat-data/cvat
    docker-compose up -d
    echo "⏳ Waiting 30 seconds for CVAT to initialize..."
    sleep 30
fi

echo "✅ CVAT is running"
echo ""
echo "Creating users..."

# Function to create a user
create_user() {
    local username=$1
    local email=$2
    local password=$3
    local is_superuser=${4:-false}
    
    echo "  Creating: $username..."
    
    docker exec cvat_server python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()

if User.objects.filter(username='$username').exists():
    print('    ⚠️  User "$username" already exists')
else:
    if $is_superuser:
        user = User.objects.create_superuser(
            username='$username',
            email='$email',
            password='$password'
        )
        print('    ✅ Superuser "$username" created')
    else:
        user = User.objects.create_user(
            username='$username',
            email='$email',
            password='$password'
        )
        print('    ✅ User "$username" created')
EOF
}

# Create admin user (superuser)
echo ""
echo "1. Creating admin user..."
create_user "aaryno" "aaryno@gmail.com" "ASDM88buffel!" true

# Create annotator accounts
echo ""
echo "2. Creating annotator accounts..."
create_user "kim" "kim@localhost" "buffelgrass2088" false
create_user "stephen" "stephen@localhost" "buffelgrass2088" false
create_user "kaitlyn" "kaitlyn@localhost" "buffelgrass2088" false

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ All User Accounts Recreated!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Users can now log in at: http://$(curl -s http://metadata.google.internal/computeMetadata/v1/instance/network-interfaces/0/access-configs/0/external-ip -H "Metadata-Flavor: Google"):8080"
echo ""
echo "Credentials:"
echo "  • aaryno  / ASDM88buffel! (admin)"
echo "  • kim     / buffelgrass2088"
echo "  • stephen / buffelgrass2088"
echo "  • kaitlyn / buffelgrass2088"
echo ""

ENDSSH

echo ""
echo "✅ Done! Users can now log in."

