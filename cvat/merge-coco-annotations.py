#!/usr/bin/env python3
"""
Merge COCO format annotation files from multiple collaborators.
Handles ID renumbering, category alignment, and validation.
"""

import json
import argparse
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict


class COCOMerger:
    """Merge multiple COCO annotation files."""
    
    def __init__(self):
        self.merged = {
            "images": [],
            "annotations": [],
            "categories": []
        }
        self.next_image_id = 1
        self.next_annotation_id = 1
        self.category_mapping = {}  # Original ID -> Merged ID
        self.stats = defaultdict(lambda: {"images": 0, "annotations": 0})
        
    def load_coco_file(self, filepath: Path) -> Dict[str, Any]:
        """Load a COCO JSON file."""
        print(f"📄 Loading: {filepath.name}")
        with open(filepath) as f:
            return json.load(f)
    
    def normalize_categories(self, coco_data: Dict[str, Any]) -> None:
        """
        Normalize category IDs across all files.
        Assumes all files use same category names (buffelgrass, soil, etc.)
        """
        if not self.merged["categories"]:
            # First file - use its categories as baseline
            self.merged["categories"] = coco_data["categories"]
            for cat in self.merged["categories"]:
                self.category_mapping[cat["id"]] = cat["id"]
            print(f"   ✓ Baseline categories: {[c['name'] for c in self.merged['categories']]}")
        else:
            # Map this file's category IDs to merged IDs by name
            name_to_merged_id = {c["name"]: c["id"] for c in self.merged["categories"]}
            
            for cat in coco_data["categories"]:
                cat_name = cat["name"]
                if cat_name in name_to_merged_id:
                    # Map original ID to merged ID
                    self.category_mapping[cat["id"]] = name_to_merged_id[cat_name]
                else:
                    # New category - add to merged
                    new_id = max(c["id"] for c in self.merged["categories"]) + 1
                    self.merged["categories"].append({
                        "id": new_id,
                        "name": cat_name,
                        "supercategory": cat.get("supercategory", "")
                    })
                    self.category_mapping[cat["id"]] = new_id
                    print(f"   ⚠️  New category added: {cat_name} (ID: {new_id})")
    
    def merge_file(self, filepath: Path, source_name: str = None) -> None:
        """Merge one COCO file into the combined dataset."""
        if source_name is None:
            source_name = filepath.stem
        
        coco_data = self.load_coco_file(filepath)
        
        # Build mapping of old image IDs to new ones
        image_id_mapping = {}
        
        # Normalize categories first
        self.normalize_categories(coco_data)
        
        # Process images
        for img in coco_data.get("images", []):
            old_id = img["id"]
            new_id = self.next_image_id
            image_id_mapping[old_id] = new_id
            
            # Create new image entry with renumbered ID
            new_img = img.copy()
            new_img["id"] = new_id
            self.merged["images"].append(new_img)
            
            self.next_image_id += 1
            self.stats[source_name]["images"] += 1
        
        # Process annotations
        for ann in coco_data.get("annotations", []):
            # Renumber IDs
            new_ann = ann.copy()
            new_ann["id"] = self.next_annotation_id
            new_ann["image_id"] = image_id_mapping[ann["image_id"]]
            
            # Map category ID
            old_cat_id = ann["category_id"]
            new_ann["category_id"] = self.category_mapping[old_cat_id]
            
            self.merged["annotations"].append(new_ann)
            
            self.next_annotation_id += 1
            self.stats[source_name]["annotations"] += 1
        
        print(f"   ✓ Added {self.stats[source_name]['images']} images, "
              f"{self.stats[source_name]['annotations']} annotations")
    
    def save_merged(self, output_path: Path) -> None:
        """Save merged COCO dataset."""
        print(f"\n💾 Saving merged dataset to: {output_path}")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.merged, f, indent=2)
        
        print(f"   ✓ Saved successfully")
    
    def print_summary(self) -> None:
        """Print merge statistics."""
        print("\n" + "=" * 70)
        print("MERGE SUMMARY")
        print("=" * 70)
        
        print("\nPer-Contributor Statistics:")
        for source, stats in self.stats.items():
            print(f"  {source}:")
            print(f"    Images: {stats['images']}")
            print(f"    Annotations: {stats['annotations']}")
        
        print(f"\nMerged Totals:")
        print(f"  Total Images: {len(self.merged['images'])}")
        print(f"  Total Annotations: {len(self.merged['annotations'])}")
        print(f"  Categories: {len(self.merged['categories'])}")
        
        print(f"\nCategory Breakdown:")
        cat_counts = defaultdict(int)
        for ann in self.merged["annotations"]:
            cat_id = ann["category_id"]
            cat_name = next(c["name"] for c in self.merged["categories"] if c["id"] == cat_id)
            cat_counts[cat_name] += 1
        
        for cat_name in sorted(cat_counts.keys()):
            print(f"  {cat_name}: {cat_counts[cat_name]} annotations")
        
        print("\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser(
        description="Merge COCO annotation files from multiple collaborators"
    )
    parser.add_argument(
        "--annotations",
        nargs="+",
        required=True,
        help="List of COCO JSON files to merge"
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output path for merged annotations (JSON)"
    )
    parser.add_argument(
        "--source-names",
        nargs="+",
        help="Optional custom names for each source (e.g., 'Alice Bob Charlie')"
    )
    
    args = parser.parse_args()
    
    print("🔄 COCO Annotation Merger")
    print("=" * 70)
    print(f"Input files: {len(args.annotations)}")
    print()
    
    # Create merger
    merger = COCOMerger()
    
    # Merge each file
    for i, ann_file in enumerate(args.annotations):
        filepath = Path(ann_file)
        if not filepath.exists():
            print(f"❌ File not found: {filepath}")
            continue
        
        source_name = None
        if args.source_names and i < len(args.source_names):
            source_name = args.source_names[i]
        
        merger.merge_file(filepath, source_name)
    
    # Save result
    output_path = Path(args.output)
    merger.save_merged(output_path)
    
    # Print summary
    merger.print_summary()
    
    print("\n✅ Merge complete!")
    print(f"\nNext steps:")
    print(f"  1. Validate: python cvat/validate-annotations.py --annotations {output_path}")
    print(f"  2. Use for training with your ML framework")
    print()


if __name__ == "__main__":
    main()

