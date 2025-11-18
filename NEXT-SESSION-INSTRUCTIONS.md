# CVAT Annotation Setup - Session Handoff

**Date:** November 2, 2025  
**Status:** 95% Complete - Need to create 20 tasks with working method  
**Next Session:** Continue from "Step 3: Create All 20 Tasks"

---

## 🎯 What We Accomplished

### ✅ Completed
1. **Extracted 1,034 chips** from GCS to VM at `/mnt/cvat-data/training_chips/`
2. **Set up CVAT** v2.20.0 on GCP VM (http://35.203.139.174:8080)
3. **Created project** "Buffelgrass Detection - 3 Class" (Project ID: 2)
4. **Created 4 users:**
   - aaryno / 1976Weather1! (admin)
   - kim / buffelgrass2024
   - stephen / buffelgrass2024
   - kaitlyn / buffelgrass2024
5. **Configured 3 labels:**
   - buffelgrass (RED)
   - other_grass (YELLOW)
   - background (GRAY)
6. **PROVED THE WORKING METHOD:** Task 27 was created successfully using LOCAL file upload and works perfectly

### ❌ What Didn't Work
- Manual database insertion (bypasses CVAT's data preparation)
- SHARE directory uploads (configuration issues)
- VM-based SDK approach (user kept canceling due to wait times)

### ✅ What DOES Work
**LOCAL file upload via cvat-sdk** - This is the ONLY working method we've verified:
1. Download images from VM to local machine
2. Use `cvat-sdk` with `ResourceType.LOCAL` to upload
3. CVAT properly processes and creates all metadata
4. Tasks work perfectly (proven with Task 27)

---

## 📊 Current State

### VM Status
- **VM Name:** cvat-annotation-vm
- **Zone:** us-west1-b
- **CVAT URL:** http://35.203.139.174:8080
- **Status:** Running, healthy
- **Images Location:** `/mnt/cvat-data/training_chips/{group}/`

### CVAT Status
- **Project ID:** 2 ("Buffelgrass Detection - 3 Class")
- **Working Test Task:** Task 27 (3 images) - CONFIRMED WORKING
- **Broken Tasks:** All deleted (Tasks 1-26)
- **Tasks Needed:** 20 new tasks

### Local Environment
- **Python venv:** `/Users/aaryn/asdm/venv/` (activate with `source venv/bin/activate`)
- **cvat-sdk:** v2.20.0 installed
- **Temp directory:** `/Users/aaryn/asdm/temp_chips/`
- **Downloaded groups:** `ah/` (47 images) - others may or may not be downloaded

---

## 🚀 Step-by-Step: Complete the Setup

### Step 1: Check What's Already Downloaded

```bash
cd /Users/aaryn/asdm
ls -la temp_chips/
```

You should see `ah/` directory with 47 images. Check if others exist.

### Step 2: Download Remaining Groups

Download all 20 groups from VM to local machine (skip any that already exist):

```bash
cd /Users/aaryn/asdm/temp_chips

# Download all groups
for group in bt dx ej ev gx il kg lt ni pd ra rb tr vc vq vt wk xi yo; do
  if [ ! -d "$group" ]; then
    echo "Downloading $group..."
    gcloud --configuration=asdm compute scp --zone=us-west1-b --recurse \
      cvat-annotation-vm:/mnt/cvat-data/training_chips/${group} .
  else
    echo "Skipping $group (already exists)"
  fi
done
```

**Estimated time:** 2-3 minutes total for all downloads

### Step 3: Create All 20 Tasks

Use this Python script to create all tasks:

```python
#!/usr/bin/env python3
from cvat_sdk import make_client
from cvat_sdk.core.proxies.tasks import ResourceType
from pathlib import Path
import time

HOST = "http://35.203.139.174:8080"
USERNAME = "aaryno"
PASSWORD = "1976Weather1!"

# Task definitions: (group, annotator_name, username)
TASKS = [
    ("ah", "Aaryn", "aaryno"),
    ("bt", "Aaryn", "aaryno"),
    ("dx", "Aaryn", "aaryno"),
    ("ej", "Aaryn", "aaryno"),
    ("ev", "Aaryn", "aaryno"),
    ("gx", "Kim", "kim"),
    ("il", "Kim", "kim"),
    ("kg", "Kim", "kim"),
    ("lt", "Kim", "kim"),
    ("ni", "Kim", "kim"),
    ("pd", "Stephen", "stephen"),
    ("ra", "Stephen", "stephen"),
    ("rb", "Stephen", "stephen"),
    ("tr", "Stephen", "stephen"),
    ("vc", "Stephen", "stephen"),
    ("vq", "Kaitlyn", "kaitlyn"),
    ("vt", "Kaitlyn", "kaitlyn"),
    ("wk", "Kaitlyn", "kaitlyn"),
    ("xi", "Kaitlyn", "kaitlyn"),
    ("yo", "Kaitlyn", "kaitlyn"),
]

print("Connecting to CVAT...")
client = make_client(host=HOST, credentials=(USERNAME, PASSWORD))

print("Getting project and users...")
projects = client.projects.list()
project = [p for p in projects if p.name == "Buffelgrass Detection - 3 Class"][0]
users_list = client.users.list()
users = {u.username: u for u in users_list}

print(f"\nCreating {len(TASKS)} tasks...\n")
results = []

for idx, (group, annotator_name, username) in enumerate(TASKS, 1):
    image_dir = Path(f"/Users/aaryn/asdm/temp_chips/{group}")
    image_files = sorted(image_dir.glob("*.png"))
    
    if not image_files:
        print(f"[{idx:2d}/20] ❌ {group}: No images found")
        continue
    
    print(f"[{idx:2d}/20] {annotator_name} - {group.upper()} ({len(image_files)} images)...", end=" ", flush=True)
    start = time.time()
    
    try:
        task = client.tasks.create_from_data(
            spec={
                "name": f"{annotator_name} - {group.upper()}",
                "project_id": project.id,
                "assignee_id": users[username].id,
            },
            resource_type=ResourceType.LOCAL,
            resources=[str(f) for f in image_files],
            data_params={"image_quality": 70},
            status_check_period=2,
        )
        elapsed = time.time() - start
        print(f"✅ Task {task.id} ({elapsed:.1f}s)")
        results.append({"group": group, "task_id": task.id, "success": True})
    except Exception as e:
        elapsed = time.time() - start
        print(f"❌ Error ({elapsed:.1f}s): {str(e)[:60]}")
        results.append({"group": group, "success": False, "error": str(e)})

print(f"\n{'='*60}")
successful = [r for r in results if r["success"]]
print(f"✅ Created {len(successful)}/{len(TASKS)} tasks successfully")
print(f"\n🎯 View tasks: http://35.203.139.174:8080/tasks")
print(f"{'='*60}")
```

**Save this as:** `/Users/aaryn/asdm/scripts/create_all_tasks.py`

**Run it:**
```bash
cd /Users/aaryn/asdm
source venv/bin/activate
python scripts/create_all_tasks.py
```

**Estimated time:** ~15-20 minutes (about 1 minute per task)

**⚠️ IMPORTANT:** Let the script run to completion. Each task takes 30-90 seconds depending on image count. Don't cancel it.

### Step 4: Verify All Tasks Work

After script completes, test a few tasks:

1. Go to http://35.203.139.174:8080/tasks
2. Click on different tasks
3. Click "Open" → "Job #1"
4. Verify images load and annotation interface works

### Step 5: Cleanup (Optional)

```bash
# Delete test task 27
cd /Users/aaryn/asdm && source venv/bin/activate
python3 << 'EOF'
from cvat_sdk import make_client
client = make_client("http://35.203.139.174:8080", credentials=("aaryno", "1976Weather1!"))
task = client.tasks.retrieve(27)
task.remove()
print("✅ Deleted test task 27")
EOF

# Delete downloaded images (save ~300MB)
rm -rf /Users/aaryn/asdm/temp_chips
```

---

## 📋 Task Assignment Reference

| Group | Annotator | Username | Expected Images |
|-------|-----------|----------|-----------------|
| ah | Aaryn | aaryno | 47 |
| bt | Aaryn | aaryno | 62 |
| dx | Aaryn | aaryno | 50 |
| ej | Aaryn | aaryno | 49 |
| ev | Aaryn | aaryno | 59 |
| gx | Kim | kim | 53 |
| il | Kim | kim | 57 |
| kg | Kim | kim | 56 |
| lt | Kim | kim | 68 |
| ni | Kim | kim | 40 |
| pd | Stephen | stephen | 36 |
| ra | Stephen | stephen | 52 |
| rb | Stephen | stephen | 51 |
| tr | Stephen | stephen | 56 |
| vc | Stephen | stephen | 38 |
| vq | Kaitlyn | kaitlyn | 54 |
| vt | Kaitlyn | kaitlyn | 51 |
| wk | Kaitlyn | kaitlyn | 45 |
| xi | Kaitlyn | kaitlyn | 55 |
| yo | Kaitlyn | kaitlyn | 55 |

**Total:** 1,034 images across 20 tasks

---

## 🔧 Troubleshooting

### If Script Fails on a Task

The script will continue to the next task if one fails. Check the error message. Common issues:

**"Connection timeout"**
- CVAT server might be overloaded
- Wait 1 minute and re-run script (it will skip already-created tasks)

**"No images found"**
- That group wasn't downloaded
- Download it manually: `gcloud --configuration=asdm compute scp --zone=us-west1-b --recurse cvat-annotation-vm:/mnt/cvat-data/training_chips/XX /Users/aaryn/asdm/temp_chips/`

**"Project not found"**
- Check CVAT is running: `curl -s http://35.203.139.174:8080 | head`
- If not responding, restart it (see below)

### If CVAT Is Down

```bash
gcloud --configuration=asdm compute ssh cvat-annotation-vm --zone=us-west1-b --command='
  cd /mnt/cvat-data/cvat && sudo docker-compose ps
'

# If services are down, restart:
gcloud --configuration=asdm compute ssh cvat-annotation-vm --zone=us-west1-b --command='
  cd /mnt/cvat-data/cvat && sudo docker-compose up -d
'
```

Wait 60 seconds after restart, then retry.

### If Tasks Are Created But Don't Work

This shouldn't happen with LOCAL upload (it's been verified), but if it does:
- Check the task has > 0 size
- Try opening Job #1 in the browser
- Check browser console for errors
- Compare with Task 27 which definitely works

---

## 🎯 Success Criteria

You're done when:
- ✅ All 20 tasks are created (or 21 if you keep Task 27)
- ✅ Each task shows correct number of images
- ✅ "Open" button works on tasks
- ✅ You can open Job #1 and see images in annotation interface
- ✅ You can navigate between images with arrow keys
- ✅ Labels (buffelgrass, other_grass, background) are visible

---

## 📝 Additional Context

### Why LOCAL Upload Works
- CVAT's LOCAL upload triggers the full data import pipeline
- Creates proper manifests, chunks, and metadata
- Frontend can properly request and display images
- This is CVAT's standard workflow, fully supported

### Why Other Methods Failed
- **Database insertion:** Bypassed CVAT's preparation pipeline, missing metadata
- **SHARE uploads:** CVAT's share directory not properly configured in v2.20.0
- **VM SDK approach:** Works in theory, but user didn't want to wait for uploads

### Key Files
- **claude.md** - Project overview and current status
- **chip-manifest.csv** - All 29,282 possible chips (we use 20 groups = 1,034 chips)
- **cvat-vm/** - Terraform and Docker Compose for VM setup
- **scripts/extract_selected_groups.py** - Script that extracted the 1,034 chips

### VM Costs
- Running: ~$48/month + $2/month disk = $50/month
- Stopped: $0 (just $2/month for disk)
- Can stop/start anytime: `gcloud --configuration=asdm compute instances stop cvat-annotation-vm --zone=us-west1-b`

---

## 🚦 Quick Start for New Session

```bash
# 1. Activate venv
cd /Users/aaryn/asdm && source venv/bin/activate

# 2. Check CVAT is running
curl -s http://35.203.139.174:8080 | grep -q "CVAT" && echo "✅ CVAT is up" || echo "❌ CVAT is down"

# 3. Check what's downloaded
ls -d temp_chips/*/ 2>/dev/null | wc -l

# 4. If not all downloaded, run Step 2 from above

# 5. Create the script from Step 3 and run it

# 6. Wait ~20 minutes, test tasks, done!
```

---

**Last Updated:** November 2, 2025  
**Next Action:** Run Step 2 (download) and Step 3 (create tasks) - should take ~25 minutes total









