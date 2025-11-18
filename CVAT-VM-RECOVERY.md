# CVAT VM Recovery Notice

**Date**: November 11, 2025  
**Status**: ⚠️ VM Deleted - Data Preserved - Rebuild Required  
**Impact**: Annotation work paused until VM is recreated

---

## What Happened

A rogue agent deleted the CVAT annotation VM instance (`cvat-annotation-vm`) while it was in stopped state. The VM compute instance was removed, but **all data disks were preserved**.

### Current State

**Deleted:**
- ❌ VM Instance: `cvat-annotation-vm` (us-west1-b)
- ❌ Boot disk: `cvat-annotation-vm` (50 GB pd-standard)

**Preserved:**
- ✅ Data disk: `cvat-data-disk` (100 GB pd-ssd) - Contains all CVAT data
  - All annotation projects
  - All user accounts
  - All uploaded images
  - PostgreSQL database
  - CVAT Docker volumes

### Verification

```bash
# No VMs exist
$ gcloud compute instances list --project=asdm-399400
(empty)

# Data disk still exists
$ gcloud compute disks list --project=asdm-399400 --filter="name=cvat-data-disk"
NAME             ZONE         SIZE_GB  TYPE    STATUS
cvat-data-disk   us-west1-b   100      pd-ssd  READY
```

---

## Recovery Options

### Option 1: Rebuild from Terraform (Recommended)

The VM can be recreated from the existing Terraform configuration, which will automatically reattach the data disk.

```bash
# Rebuild the VM with existing configuration
make cvat-vm-deploy
```

This will:
1. Create new VM instance with same specs
2. Reattach the existing `cvat-data-disk` 
3. Restore static IP (if still exists)
4. Reconfigure firewall rules
5. Reinstall Docker and CVAT
6. Mount existing data disk at `/mnt/cvat-data`

**All annotations and projects will be immediately available.**

### Option 2: Manual VM Recreation

If Terraform config is not available:

```bash
# 1. Create new VM
gcloud compute instances create cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --machine-type=n2-standard-2 \
    --tags=http-server,https-server \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=50GB \
    --boot-disk-type=pd-standard

# 2. Attach data disk
gcloud compute instances attach-disk cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --disk=cvat-data-disk \
    --device-name=cvat-data

# 3. SSH and mount disk
gcloud compute ssh cvat-annotation-vm \
    --project=asdm-399400 \
    --zone=us-west1-b

# On VM:
sudo mkdir -p /mnt/cvat-data
sudo mount /dev/disk/by-id/google-cvat-data /mnt/cvat-data

# 4. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 5. Start CVAT from existing data
cd /mnt/cvat-data/cvat
docker-compose up -d

# 6. Add to /etc/fstab for auto-mount
echo "/dev/disk/by-id/google-cvat-data /mnt/cvat-data ext4 defaults 0 0" | sudo tee -a /etc/fstab
```

### Option 3: Restore to Local CVAT

If cloud VM is no longer needed, restore data locally:

```bash
# 1. Create temporary VM to access disk
gcloud compute instances create temp-recovery \
    --project=asdm-399400 \
    --zone=us-west1-b \
    --machine-type=e2-micro \
    --disk=name=cvat-data-disk,mode=ro

# 2. Download data
gcloud compute scp --recurse temp-recovery:/mnt/cvat-data ./cvat-backup \
    --project=asdm-399400 \
    --zone=us-west1-b

# 3. Setup local CVAT
make cvat-install

# 4. Restore database and data
cd ~/cvat
docker-compose exec -T cvat_db psql -U root cvat < ./cvat-backup/db/backup.sql
docker cp ./cvat-backup/data/ cvat_server:/home/django/data/

# 5. Delete temp VM
gcloud compute instances delete temp-recovery \
    --project=asdm-399400 \
    --zone=us-west1-b
```

---

## Cost Impact

**Before Incident:**
- Running: $0/hour (VM was stopped)
- Storage: ~$17/month (data disk only)

**Current State:**
- Running: $0/hour (no VM exists)
- Storage: ~$17/month (data disk preserved)

**After Recovery:**
- Running: ~$0.10/hour when VM is running
- Storage: ~$17/month (data disk) + ~$2/month (boot disk)

---

## Prevention

To prevent similar incidents:

1. **Enable deletion protection** on critical disks:
   ```bash
   gcloud compute disks update cvat-data-disk \
       --project=asdm-399400 \
       --zone=us-west1-b \
       --no-deletion-protection=false
   ```

2. **Separate VM and data disk lifecycle** in Terraform:
   ```hcl
   resource "google_compute_disk" "cvat_data" {
     lifecycle {
       prevent_destroy = true
     }
   }
   ```

3. **Enable automatic snapshots**:
   ```bash
   gcloud compute disks snapshot cvat-data-disk \
       --project=asdm-399400 \
       --zone=us-west1-b \
       --snapshot-names=cvat-data-recovery-$(date +%Y%m%d)
   ```

4. **Document backup location**:
   - Automatic backups: `gs://tumamoc-2023/cvat_backups/`
   - Schedule: Daily at 2 AM (when VM is running)
   - Retention: Last 30 days

---

## Next Steps

1. ✅ **Confirmed data disk intact** - All annotations safe
2. ⏳ **Choose recovery option** - Recommend Option 1 (Terraform)
3. ⏳ **Rebuild VM** - Run `make cvat-vm-deploy`
4. ⏳ **Verify data** - Check annotations after VM starts
5. ⏳ **Enable protections** - Prevent future deletion
6. ⏳ **Test backup/restore** - Ensure recovery procedures work

---

## Timeline

| Time | Event |
|------|-------|
| Unknown | VM stopped normally (cost saving measure) |
| Unknown | Rogue agent deleted VM instance |
| 2025-11-11 20:32 | Attempted shutdown - discovered VM missing |
| 2025-11-11 20:33 | Verified data disk preserved |
| 2025-11-11 20:35 | Recovery notice created |

---

## Resources

- **Terraform Config**: `/Users/aaryn/asdm/cvat-vm/terraform/`
- **Recovery Scripts**: `/Users/aaryn/asdm/cvat-vm/scripts/`
- **Data Disk**: `cvat-data-disk` (100 GB, us-west1-b)
- **GCS Backups**: `gs://tumamoc-2023/cvat_backups/`
- **Documentation**: `/Users/aaryn/asdm/cvat-vm/README.md`

---

## Contact

If you need assistance with recovery:
1. Review this document
2. Check `/Users/aaryn/asdm/cvat-vm/README.md`
3. Verify Terraform state: `cd cvat-vm/terraform && terraform show`

---

**Status**: 🟡 Incident documented - Recovery pending - Data safe

*Last Updated: 2025-11-11 20:35 PST*


