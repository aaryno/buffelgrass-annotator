# Finding the Old CVAT Data Disk

**Problem**: VM was recovered but doesn't have the old data (user accounts, annotations, tasks). Had to recreate everything yesterday.

**Likely Cause**: The VM was rebuilt with a NEW empty data disk instead of attaching the OLD data disk that contains all the annotation work.

---

## Step 1: Check What's Currently Attached

SSH into the current VM and check what disks are mounted:

```bash
# SSH into the VM (or have someone with access do this)
gcloud compute ssh cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b

# Once on the VM, check mounted disks
lsblk
df -h

# Look for what's mounted at /mnt/cvat-data
mount | grep cvat
ls -la /mnt/cvat-data/cvat/
```

**What to look for:**
- If `/mnt/cvat-data` is empty or has only new files (from yesterday)
- The disk size (should be 100 GB for the old data disk)
- Creation timestamps of files

---

## Step 2: List ALL Available Disks in Project

Run this command (requires compute.disks.list permission):

```bash
gcloud compute disks list --project=asdm-399400 \
    --format="table(name,zone,sizeGb,type,creationTimestamp,users)" \
    --sort-by=creationTimestamp
```

**Expected disks from Nov 11 investigation:**
- `cvat-data-disk` (100 GB pd-ssd, us-west1-b) - **OLD DATA DISK** ⭐
- `cvat-annotation-vm` (50 GB pd-standard, us-west1-b) - Boot disk
- Possibly a NEW data disk created during rebuild

**Key Question**: Which disk is currently attached to the VM?

---

## Step 3: Check Disk Attachment Status

```bash
# See what disks are attached to the current VM
gcloud compute instances describe cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --format="table(disks[].deviceName,disks[].source,disks[].diskSizeGb)"
```

**Look for**:
- Is `cvat-data-disk` (100 GB) attached?
- Or is there a different/new data disk attached?

---

## Step 4: Find the Disk with Old Data

If the wrong disk is attached, you need to find the right one:

### Option A: Check Disk Details and Creation Times

```bash
# Get details on the cvat-data-disk
gcloud compute disks describe cvat-data-disk \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --format="table(name,sizeGb,type,creationTimestamp,lastAttachTimestamp,lastDetachTimestamp)"
```

**Key timestamps:**
- `creationTimestamp`: When the disk was created
- `lastAttachTimestamp`: When it was last attached to a VM
- `lastDetachTimestamp`: When it was detached

**If this disk was created BEFORE your annotation work** (weeks ago), this is the one with data!

### Option B: List All Disks and Compare

```bash
# List all disks with "cvat" in the name
gcloud compute disks list --project=asdm-399400 \
    --filter="name:cvat" \
    --format="table(name,zone,sizeGb,type,creationTimestamp)"
```

**Look for:**
- Multiple disks with "cvat" in the name
- Older creation dates = likely has data
- 100 GB pd-ssd = the original data disk specification

---

## Step 5: Mount the Correct Disk (if it's not attached)

If you identify that the WRONG disk is currently attached:

### 5a. Stop CVAT

```bash
# On the VM
cd /mnt/cvat-data/cvat
docker-compose down
```

### 5b. Detach Current Data Disk

```bash
# From your local machine (requires permissions)
gcloud compute instances detach-disk cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --disk=CURRENT_DISK_NAME
```

### 5c. Attach the OLD Data Disk

```bash
# Attach the disk with old data
gcloud compute instances attach-disk cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --disk=cvat-data-disk \
    --device-name=cvat-data
```

### 5d. Mount and Verify

```bash
# SSH back into VM
gcloud compute ssh cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b

# Mount the disk
sudo umount /mnt/cvat-data 2>/dev/null  # Unmount if something is there
sudo mount /dev/disk/by-id/google-cvat-data /mnt/cvat-data

# Check for old data
ls -la /mnt/cvat-data/cvat/
ls -la /mnt/cvat-data/cvat/data/
ls -la /mnt/cvat-data/cvat/volumes/

# Look for:
# - Docker volumes from weeks ago
# - PostgreSQL data directory
# - Uploaded images
# - Timestamps from when annotation work was done
```

### 5e. Start CVAT with Old Data

```bash
cd /mnt/cvat-data/cvat
docker-compose up -d

# Wait for startup
sleep 60

# Check if old users exist
docker-compose exec cvat_server python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
User = get_user_model()
for user in User.objects.all():
    print(f"User: {user.username}, Email: {user.email}, Created: {user.date_joined}")
EOF
```

**Expected output if correct disk:**
- Users: aaryno, kim, stephen, kaitlyn
- Creation dates from weeks ago

---

## Step 6: Check for Snapshots (Backup Recovery)

If the old disk is truly gone or corrupted, check for snapshots:

```bash
# List all snapshots
gcloud compute snapshots list --project=asdm-399400 \
    --filter="sourceDisk:cvat" \
    --format="table(name,sourceDisk,creationTimestamp,diskSizeGb)"

# If snapshots exist, create a disk from the most recent one
gcloud compute disks create cvat-data-disk-recovered \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --source-snapshot=SNAPSHOT_NAME \
    --type=pd-ssd \
    --size=100GB
```

---

## Step 7: Check GCS Backups

The project should have automated backups to Google Cloud Storage:

```bash
# List backup directories
gsutil ls gs://tumamoc-2023/cvat_backups/

# Check for database backups
gsutil ls -lh gs://tumamoc-2023/cvat_backups/db/

# Check for data backups
gsutil ls -lh gs://tumamoc-2023/cvat_backups/data/
```

**Look for:**
- Backup files dated BEFORE you recreated everything (before yesterday)
- Database dumps (`.sql` or `.sql.gz` files)
- Data directory backups

### Restore from GCS Backup (if found)

```bash
# On the VM, after CVAT is running

# 1. Download database backup from before deletion
gsutil ls -l gs://tumamoc-2023/cvat_backups/db/*.sql.gz | grep "2025-11-0[1-7]"
# ^ Look for backups from Nov 1-7 (before Nov 11 deletion)

gsutil cp gs://tumamoc-2023/cvat_backups/db/cvat_db_20251107_020000.sql.gz /tmp/
gunzip /tmp/cvat_db_20251107_020000.sql.gz

# 2. Stop CVAT and restore database
cd /mnt/cvat-data/cvat
docker-compose stop cvat_server

# Drop and recreate database
docker-compose exec cvat_db psql -U root -c "DROP DATABASE cvat;"
docker-compose exec cvat_db psql -U root -c "CREATE DATABASE cvat;"

# Restore from backup
docker-compose exec -T cvat_db psql -U root cvat < /tmp/cvat_db_20251107_020000.sql

# 3. Restore data files
gsutil -m rsync -r \
    gs://tumamoc-2023/cvat_backups/data/20251107/ \
    /mnt/cvat-data/cvat/data/

# 4. Restart CVAT
docker-compose start cvat_server
sleep 30

# 5. Test login
# Try: http://VM_IP:8080
# Username: kaitlyn
# Password: buffelgrass2088
```

---

## Diagnostic Checklist

Run through these checks to identify the issue:

- [ ] Check what disk is currently mounted at `/mnt/cvat-data`
- [ ] List all "cvat" disks and note their creation dates
- [ ] Check disk attachment status on current VM
- [ ] Identify which disk has timestamps from BEFORE yesterday
- [ ] Look for database files in `/mnt/cvat-data/cvat/volumes/cvat_db/`
- [ ] Check for uploaded images in `/mnt/cvat-data/cvat/data/`
- [ ] List available snapshots
- [ ] Check GCS backup bucket for old backups
- [ ] Compare file timestamps to determine which disk has old data

---

## Quick Commands for Person with Permissions

Share these with whoever has GCP project access:

```bash
# 1. List all disks and their details
gcloud compute disks list --project=asdm-399400 --format=yaml > all-disks.yaml
cat all-disks.yaml

# 2. Check what's attached to VM
gcloud compute instances describe cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    | grep -A 10 "disks:"

# 3. Check for snapshots
gcloud compute snapshots list --project=asdm-399400

# 4. SSH and check mounted disks
gcloud compute ssh cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --command="lsblk && df -h && ls -la /mnt/cvat-data/cvat/"
```

---

## Most Likely Scenarios

### Scenario 1: Wrong Disk Attached
- VM was rebuilt with a NEW empty data disk
- Old `cvat-data-disk` (100 GB) still exists but isn't attached
- **Solution**: Detach new disk, attach old disk, restart CVAT

### Scenario 2: Disk Was Overwritten
- Old disk was attached but CVAT was reinstalled, overwriting data
- **Solution**: Restore from GCS backup or snapshot (if available)

### Scenario 3: Boot Disk Confusion
- The 50 GB boot disk was recreated (expected)
- But the 100 GB data disk path changed
- **Solution**: Find correct mount point and remount

### Scenario 4: Multiple Data Disks
- There are now TWO data disks (old and new)
- Wrong one is attached
- **Solution**: Identify and attach the older disk

---

## Next Steps

1. **Have someone with GCP access run the diagnostic commands above**
2. **Identify which disk has the old data** (look for creation timestamps)
3. **Attach the correct disk** if it's not currently mounted
4. **If disk is gone, restore from GCS backup** (if backups exist)
5. **Document which disk is which** to prevent future confusion

---

## Contact Information

If the old data is truly lost:
- Check with project owner if they have local backups
- Look for exported annotation files (`.zip` or `.json` from CVAT exports)
- Check if annotators (Kim, Stephen, Kaitlyn) downloaded their work
- Review email attachments or shared drives for exports

The annotation work might still be recoverable even if the VM disk is lost!

---

*Created: 2025-11-14 21:00 PST*
*Issue: Rebuilt VM has fresh data instead of old annotations*

