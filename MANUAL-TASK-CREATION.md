# Manual CVAT Task Creation Guide

## ✅ Project Created Successfully

**Project:** Buffelgrass Detection - 3 Class  
**Project ID:** 2  
**URL:** http://35.203.139.174:8080/projects/2

**Labels:**
- 🔴 **buffelgrass** (red) - Target invasive species
- 🟡 **other_grass** (yellow) - Native grasses  
- ⚪ **background** (gray) - Everything else

**Login:** `aaryno` / `1976Weather1!`

## Create Tasks Manually

Since the SDK is having compatibility issues, create tasks via the web UI:

### For Each Group:

1. **Go to Tasks** → Click **"Create new task"**

2. **Fill in task details:**
   - **Name:** `Aaryn - AH` (format: Annotator - GROUP)
   - **Project:** Select "Buffelgrass Detection - 3 Class"
   - **Subset:** Leave blank or "train"

3. **Upload images:**
   
   **Option A: From local** (slower but easier)
   - Click "Select files"
   - Browse to where you downloaded chips
   - Select all PNG files from that group folder
   
   **Option B: From VM** (faster)
   - Use "Connected file share" 
   - Path: `/mnt/cvat-data/training_chips/{group}/`
   - Select all files

4. **Click "Submit"**

5. **Repeat for each group**

### Group Assignments:

| Annotator | Groups | Count |
|-----------|--------|-------|
| Aaryn | ah, bt, dx, ej, ev | 267 chips |
| Kim | gx, il, kg, lt, ni | 274 chips |
| Stephen | pd, ra, rb, tr, vc | 233 chips |
| Kaitlyn | vq, vt, wk, xi, yo | 260 chips |

### Example Task Names:
- `Aaryn - AH` (47 chips)
- `Aaryn - BT` (62 chips)
- `Kim - GX` (53 chips)
- etc...

## Alternative: Create from VM with Shell Script

If manual is too tedious, we can create a shell script that uses CVAT's CLI or Django management commands directly on the VM.

Let me know if you can see the project, and whether you want to:
1. Create tasks manually (20 tasks, ~10-15 minutes)
2. Debug the SDK issue  
3. Create a VM-side script

## Quick Test

Create ONE test task first:
1. Project: "Buffelgrass Detection - 3 Class"
2. Name: "Test - AH"
3. Upload from: `/mnt/cvat-data/training_chips/ah/`
4. Verify you can open it and see the annotation interface

Once that works, we can batch create the rest!









