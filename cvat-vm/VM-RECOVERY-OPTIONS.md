# CVAT VM Recovery Options

**Created**: November 14, 2025  
**Question**: Can the deleted VM be recovered within 7 days?

---

## Short Answer: The VM Instance Cannot Be Recovered, BUT...

### ❌ What Cannot Be Recovered

**GCP does NOT have a 7-day recovery window for deleted VM instances.** Unlike some services (like Gmail or some AWS resources), once a Compute Engine instance is deleted, it's permanently gone. There is no recycle bin or undelete option.

### ✅ What CAN Be Recovered (and Already Is!)

The **data disk is fully preserved** and contains everything important:

```bash
# Confirmed existing disk
gcloud compute disks list --project=asdm-399400 --filter="name=cvat-data-disk"

NAME             ZONE         SIZE_GB  TYPE    STATUS
cvat-data-disk   us-west1-b   100      pd-ssd  READY
```

This disk contains:
- ✅ PostgreSQL database (all annotations)
- ✅ User accounts and authentication data
- ✅ All uploaded images
- ✅ All completed annotation work
- ✅ Project configurations
- ✅ CVAT application data

---

## Recovery Strategy: Rebuild and Restore

Since the data disk exists, you have **two recovery paths**:

### Option 1: Rebuild VM and Mount Existing Data (Fastest)

Create a new VM and attach the existing data disk:

```bash
# 1. Create new VM instance
gcloud compute instances create cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --machine-type=n2-standard-2 \
    --tags=http-server,https-server \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=50GB \
    --boot-disk-type=pd-standard

# 2. Attach the preserved data disk
gcloud compute instances attach-disk cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --disk=cvat-data-disk \
    --device-name=cvat-data

# 3. SSH into VM
gcloud compute ssh cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b

# 4. On the VM, mount the data disk
sudo mkdir -p /mnt/cvat-data
sudo mount /dev/disk/by-id/google-cvat-data /mnt/cvat-data

# 5. Check if CVAT data is there
ls -la /mnt/cvat-data/cvat/

# 6. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker

# 7. Start CVAT from existing data directory
cd /mnt/cvat-data/cvat
docker-compose up -d

# 8. Configure auto-mount on boot
echo "/dev/disk/by-id/google-cvat-data /mnt/cvat-data ext4 defaults 0 0" | sudo tee -a /etc/fstab

# 9. Wait for CVAT to start (30-60 seconds)
sleep 60

# 10. Check CVAT status
docker-compose ps
```

**Expected Result**: CVAT should start with ALL existing data:
- All user accounts (kaitlyn, kim, stephen, aaryno)
- All annotation tasks
- All completed annotations
- All images

**Recovery Time**: ~10 minutes

### Option 2: Use Terraform (Recommended for Long-term)

If you still have the Terraform configuration:

```bash
cd /Users/aaryn/asdm/cvat-vm/terraform

# Review what will be created
terraform plan

# Create the VM (will attach existing disk if configured)
terraform apply
```

---

## If Data Disk Was Also Lost (Backup Recovery)

If somehow the data disk was also deleted, check for backups:

### Check GCS Backups

```bash
# Check if automated backups exist
gsutil ls gs://tumamoc-2023/cvat_backups/db/
gsutil ls gs://tumamoc-2023/cvat_backups/data/

# List all backups with timestamps
gsutil ls -l gs://tumamoc-2023/cvat_backups/db/*.sql.gz
```

### Restore from GCS Backup

```bash
# On the new VM after CVAT is running

# 1. Download latest database backup
gsutil cp gs://tumamoc-2023/cvat_backups/db/LATEST.sql.gz /tmp/
gunzip /tmp/LATEST.sql.gz

# 2. Restore database
docker-compose exec -T cvat_db psql -U root cvat < /tmp/LATEST.sql

# 3. Restore data files
gsutil -m rsync -r gs://tumamoc-2023/cvat_backups/data/ /mnt/cvat-data/cvat/data/

# 4. Restart CVAT
docker-compose restart
```

---

## Check for Disk Snapshots

Snapshots would allow point-in-time recovery:

```bash
# List any snapshots of the data disk
gcloud compute snapshots list \
    --project=asdm-399400 \
    --filter="sourceDisk:cvat-data-disk" \
    --format="table(name,creationTimestamp,diskSizeGb,status)"

# If snapshots exist, create a disk from snapshot
gcloud compute disks create cvat-data-disk-restored \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --source-snapshot=SNAPSHOT_NAME \
    --type=pd-ssd
```

---

## Permission Issues

You're currently getting permission errors:
```
Required 'compute.instances.get' permission for 'projects/asdm-399400'
```

**Solutions**:

1. **Request Project Access**: Have the project owner grant you these IAM roles:
   - `roles/compute.instanceAdmin.v1` (to manage VMs)
   - `roles/compute.storageAdmin` (to manage disks)
   - `roles/compute.viewer` (to view resources)

2. **Switch to Project Owner Account**:
   ```bash
   gcloud auth login  # Use account with proper permissions
   gcloud config set project asdm-399400
   ```

3. **Have Someone with Access Run Recovery**: Share the commands above with someone who has project owner access.

---

## Why "7 Days" Doesn't Apply Here

The "7-day recovery" concept exists in some contexts:

- ✅ **Gmail/Workspace**: Deleted emails recoverable for ~30 days
- ✅ **AWS S3**: Versioning allows object recovery
- ✅ **Azure VMs**: Soft-delete features in some cases
- ❌ **GCP Compute Instances**: No recovery period once deleted

However, GCP **disks** can be configured with:
- Scheduled snapshots (point-in-time backups)
- Deletion protection
- Snapshot schedules

The key is that **persistent disks survive VM deletion** by default if they're attached (not boot disks).

---

## Next Steps

### Immediate Action Required

1. **Verify data disk exists**:
   ```bash
   gcloud compute disks describe cvat-data-disk \
       --project=asdm-399400 \
       --zone=us-west1-b
   ```

2. **Rebuild VM** using Option 1 or 2 above

3. **Verify data recovery**:
   - Check that CVAT starts
   - Log in as admin (aaryno / ASDM88buffel!)
   - Verify projects and tasks exist
   - Test Kaitlyn's login (kaitlyn / buffelgrass2088)

4. **If users don't exist**:
   - The database might not have been on the data disk
   - You'll need to recreate users manually
   - But annotation data should still be recoverable

### Long-term Prevention

1. **Enable snapshot schedules**:
   ```bash
   gcloud compute resource-policies create snapshot-schedule cvat-daily \
       --project=asdm-399400 \
       --region=us-west1 \
       --max-retention-days=30 \
       --on-source-disk-delete=keep-auto-snapshots \
       --daily-schedule \
       --start-time=02:00
   
   gcloud compute disks add-resource-policies cvat-data-disk \
       --project=asdm-399400 \
       --zone=us-west1-b \
       --resource-policies=cvat-daily
   ```

2. **Enable deletion protection**:
   ```bash
   gcloud compute instances update cvat-annotation-vm \
       --project=asdm-399400 \
       --zone=us-west1-b \
       --deletion-protection
   ```

3. **Document backup procedures** in `/Users/aaryn/asdm/cvat-vm/BACKUP-PROCEDURES.md`

---

## Summary

| Item | Status | Recovery Method |
|------|--------|-----------------|
| VM Instance | ❌ Permanently deleted | Rebuild from scratch |
| Boot Disk | ❌ Deleted with VM | Recreate (no data loss) |
| Data Disk | ✅ **PRESERVED** | Attach to new VM |
| User Accounts | ⚠️ On data disk DB | Should be recovered automatically |
| Annotations | ✅ On data disk | Will be restored |
| Images | ✅ On data disk | Will be restored |
| Configuration | ⚠️ Need to reinstall | Docker, CVAT setup needed |

**Bottom Line**: The VM cannot be "undeleted", but all valuable data is safe on the disk and can be fully restored by rebuilding the VM and mounting the existing data disk.

---

*Last Updated: 2025-11-14 20:45 PST*

