# Annotation Sharing and Merging Guide

## Overview

When multiple collaborators annotate different chip sets, you need to:
1. Export annotations from each collaborator
2. Transfer annotation files to you
3. Merge annotations into a master dataset
4. Export for model training

## Three Approaches

### Option 1: Export/Import Projects (Best for Complete Separation)
### Option 2: Export Task Annotations (Best for Same Project)
### Option 3: Direct Database Backup (Advanced)

---

## Option 1: Export/Import Entire Projects ⭐

**Use when**: Each collaborator has their own independent project

### For Collaborators (Windows):

**1. Export Project**
```batch
REM In CVAT web UI:
REM 1. Go to Projects
REM 2. Click on your project (e.g., "Buffelgrass - Collaborator A")
REM 3. Click Actions → Export dataset
REM 4. Format: "CVAT for images 1.1" or "COCO 1.0"
REM 5. Click "Export"
REM 6. Download the .zip file
```

**2. Send File**
- Email, Google Drive, Dropbox, etc.
- File name example: `buffelgrass-collaborator-a-2024-11-01.zip`

### For You (Mac):

**Import and Merge:**
```bash
# 1. Save all collaborator exports to a directory
mkdir -p ~/asdm/cvat/collaborator-exports
# Place files: collaborator-a.zip, collaborator-b.zip, etc.

# 2. Run merge script
python cvat/merge-annotations.py \
    --exports ~/asdm/cvat/collaborator-exports/*.zip \
    --output ~/asdm/data/merged-annotations/
```

---

## Option 2: Export Task Annotations (Recommended) ⭐⭐⭐

**Use when**: All collaborators use the same project/label structure

### For Collaborators (Windows):

**Export Individual Task:**
```
1. Open CVAT → Tasks
2. Select your task (e.g., "Chips 1-100")
3. Click Actions → Export task dataset
4. Format: COCO 1.0 (for semantic segmentation)
5. Save annotations: true
6. Click Export
7. Download annotations.zip

File structure:
  annotations.zip
  ├── annotations/
  │   └── instances_default.json  ← COCO format annotations
  └── images/
      └── [your chips]
```

**What to Send:**
- Just the `instances_default.json` file (small, ~KB-MB)
- Or the full annotations.zip if you need to verify images

### For You (Mac):

**Merge COCO Annotations:**
```bash
# Use the merge script
python cvat/merge-coco-annotations.py \
    --annotations collaborator-a.json collaborator-b.json collaborator-c.json \
    --output merged-annotations.json \
    --image-dir ~/asdm/data/training_chips
```

---

## Option 3: Database Backup (Advanced)

**Use when**: You want complete database state including users, projects, everything

### For Collaborators:

**Backup Database:**
```batch
REM backup-annotations.bat
docker exec cvat_db pg_dump -U root -d cvat > cvat_backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%.sql

REM This creates: cvat_backup_20241101.sql
```

**Send the .sql file** (typically 1-10 MB)

### For You:

**Merge is complex** - requires SQL knowledge to combine databases.
Better to use Options 1 or 2.

---

## Detailed: COCO Format Merging (Option 2)

### COCO JSON Structure:
```json
{
  "images": [
    {"id": 1, "file_name": "chip_001.png", "width": 1024, "height": 1024}
  ],
  "annotations": [
    {
      "id": 1,
      "image_id": 1,
      "category_id": 1,
      "segmentation": [[x1, y1, x2, y2, ...]],
      "area": 12345,
      "bbox": [x, y, width, height]
    }
  ],
  "categories": [
    {"id": 1, "name": "buffelgrass"},
    {"id": 2, "name": "soil"},
    ...
  ]
}
```

### Merging Process:

1. **Load all annotation files**
2. **Renumber IDs** (image_id, annotation_id to avoid conflicts)
3. **Verify categories match** (all use same 8 labels)
4. **Combine arrays** (images[], annotations[], categories[])
5. **Save merged file**

---

## Validation After Merging

### Check Completeness:
```bash
# Count annotations per collaborator
python cvat/validate-merge.py \
    --merged merged-annotations.json \
    --sources collaborator-*.json

# Output:
# Collaborator A: 450 images, 2,340 annotations
# Collaborator B: 380 images, 1,890 annotations  
# Collaborator C: 520 images, 2,670 annotations
# Merged Total: 1,350 images, 6,900 annotations ✓
```

### Verify Label Consistency:
```bash
# Ensure all 8 labels present
python cvat/check-labels.py --annotations merged-annotations.json

# Should show:
# ✓ buffelgrass: 3,245 annotations
# ✓ soil: 1,876 annotations
# ✓ road: 567 annotations
# ✓ building: 234 annotations
# ✓ car: 123 annotations
# ✓ tree_shrub: 678 annotations
# ✓ cactus: 89 annotations
# ✓ other_grass: 88 annotations
```

---

## Best Practices

### For Collaborators:

1. **Export regularly** (daily or weekly)
2. **Use consistent naming**: `yourname-YYYYMMDD.zip`
3. **Export both**:
   - Annotations only (quick, small)
   - Full dataset with images (backup)
4. **Verify before sending**: Open the .zip, check files are present

### For You (Lead):

1. **Track what you've received**:
   ```
   collaborator-exports/
   ├── alice-20241101.zip ✓
   ├── alice-20241108.zip ✓
   ├── bob-20241103.zip ✓
   └── bob-20241110.zip ✓
   ```

2. **Version your merges**:
   ```bash
   merged-annotations-v1-20241101.json
   merged-annotations-v2-20241108.json  # Added Alice's new batch
   ```

3. **Keep originals**: Don't delete collaborator exports

4. **Verify counts**: Use validation scripts

---

## Common Issues and Solutions

### Issue: Different Label Sets

**Problem**: Collaborator used different label names

**Solution**:
```bash
# Map labels before merging
python cvat/remap-labels.py \
    --input collaborator-wrong-labels.json \
    --mapping 'Buffelgrass->buffelgrass,Soil->soil' \
    --output collaborator-fixed.json
```

### Issue: Duplicate Annotations

**Problem**: Same chip annotated by multiple people

**Solution**: Either:
- Assign non-overlapping chips (prevention)
- Use consensus/voting (keep majority)
- Manual review (you decide)

### Issue: Different Image Names

**Problem**: Chips have different names on different machines

**Solution**: Use chip manifest to map filenames:
```bash
# Normalize filenames based on chip coordinates
python cvat/normalize-chip-names.py \
    --annotations collaborator.json \
    --manifest chip-manifest.csv \
    --output normalized.json
```

---

## Export Formats Supported

### COCO (Recommended for Training):
- **Pros**: Standard format, works with PyTorch, TensorFlow, YOLO
- **Cons**: Larger file size
- **Use for**: Model training

### CVAT Format:
- **Pros**: Complete CVAT project structure
- **Cons**: CVAT-specific
- **Use for**: Re-importing to CVAT

### Pascal VOC:
- **Pros**: Simple XML format
- **Cons**: Less metadata
- **Use for**: Legacy workflows

### Datumaro:
- **Pros**: Intel's format, works with OpenVINO
- **Cons**: Less common
- **Use for**: GETI/OpenVINO training

---

## Complete Workflow Example

### Week 1: Distribute Work
```bash
# You: Extract and distribute chips
python scripts/batch_chip_extractor.py --max-cogs 30

# Divide chips:
chips 1-10   → Alice   (alice-chips.zip)
chips 11-20  → Bob     (bob-chips.zip)  
chips 21-30  → Charlie (charlie-chips.zip)

# Each person starts annotating in their CVAT
```

### Week 2: Collect Annotations
```bash
# Collaborators export and send
Alice   → alice-20241108.zip
Bob     → bob-20241108.zip
Charlie → charlie-20241108.zip

# You merge
python cvat/merge-coco-annotations.py \
    --annotations alice.json bob.json charlie.json \
    --output merged-week2.json
```

### Week 3: Train Model
```bash
# Use merged annotations for training
python train_segmentation.py \
    --annotations merged-week2.json \
    --images ~/asdm/data/training_chips/ \
    --labels buffelgrass,soil,road,building,car,tree_shrub,cactus,other_grass
```

---

## Automated Sync (Advanced)

For ongoing collaboration, set up automatic sync:

```bash
# Collaborators upload to shared folder (Google Drive, Dropbox)
# You run periodic merge:
crontab -e
# Add: 0 2 * * * cd ~/asdm && ./cvat/auto-merge-annotations.sh
```

---

## Summary

**Recommended Approach**: **Option 2 (Task Export/Merge)**

1. Each collaborator exports their task as COCO format
2. Send you the `instances_default.json` file  
3. You merge all JSON files
4. Validate the merge
5. Use merged annotations for training

**Simple, efficient, and works with all ML frameworks!**


