#!/usr/bin/env python3
"""
Test chip extraction with just 2 COGs to verify the process works.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from chip_extractor import generate_chips_for_image
from google.cloud import storage
import tempfile
import os

def test_extraction():
    """Extract test chips from 2 COGs."""
    
    print("🧪 Testing chip extraction...")
    print()
    
    # Setup
    bucket_name = "tumamoc-2023"
    test_output = "/tmp/test_chips"
    os.makedirs(test_output, exist_ok=True)
    
    # Get first 2 COGs
    print("📋 Finding test COGs...")
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    
    cog_blobs = list(bucket.list_blobs(prefix="cogs/", max_results=2))
    
    if not cog_blobs:
        print("❌ No COGs found in gs://tumamoc-2023/cogs/")
        return False
    
    print(f"✅ Found {len(cog_blobs)} test COGs:")
    for blob in cog_blobs:
        print(f"   - {blob.name}")
    print()
    
    # Extract 2 chips from each COG
    success_count = 0
    for i, blob in enumerate(cog_blobs, 1):
        cog_path = f"gs://{bucket_name}/{blob.name}"
        cog_name = Path(blob.name).stem
        
        print(f"[{i}/{len(cog_blobs)}] Extracting from {cog_name}...")
        
        try:
            chips = generate_chips_for_image(
                image_path=cog_path,
                output_dir=test_output,
                n_chips=2,
                chip_size=1024,
                output_format='png'
            )
            
            print(f"   ✓ Extracted {len(chips)} chips")
            for chip in chips:
                chip_file = Path(test_output) / chip
                if chip_file.exists():
                    size_kb = chip_file.stat().st_size / 1024
                    print(f"     - {chip} ({size_kb:.1f} KB)")
                else:
                    print(f"     ✗ {chip} (not found!)")
            
            success_count += 1
            
        except Exception as e:
            print(f"   ✗ Failed: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print()
    print("=" * 60)
    if success_count == len(cog_blobs):
        print("✅ Test PASSED - Chip extraction is working!")
        print(f"   Extracted chips to: {test_output}")
        print()
        print("📊 Summary:")
        chip_files = list(Path(test_output).glob("*.png"))
        print(f"   Total chips: {len(chip_files)}")
        total_size = sum(f.stat().st_size for f in chip_files)
        print(f"   Total size: {total_size / 1024 / 1024:.2f} MB")
        print()
        print("✅ Ready to run full extraction!")
        return True
    else:
        print(f"❌ Test FAILED - Only {success_count}/{len(cog_blobs)} COGs succeeded")
        return False


if __name__ == "__main__":
    success = test_extraction()
    sys.exit(0 if success else 1)

