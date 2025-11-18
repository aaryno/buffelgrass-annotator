#!/usr/bin/env python3
"""
Setup CVAT project on cloud VM with multiple tasks for parallel annotation.
"""

import os
import sys
from pathlib import Path

try:
    from cvat_sdk import make_client
    from cvat_sdk.core.proxies.tasks import ResourceType
except ImportError:
    print("❌ cvat-sdk not installed. Installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "cvat-sdk"])
    from cvat_sdk import make_client
    from cvat_sdk.core.proxies.tasks import ResourceType


def setup_buffelgrass_project(
    host: str,
    username: str,
    password: str,
    image_base_dir: str = "/mnt/cvat-data/training_chips",
    num_folders: int = 10
):
    """
    Setup Buffelgrass Detection project with multiple tasks.
    
    Args:
        host: CVAT server URL (e.g., http://35.203.139.174:8080)
        username: CVAT username
        password: CVAT password
        image_base_dir: Base directory containing folders 01-10
        num_folders: Number of folders to create tasks for (1-10)
    """
    print(f"🔗 Connecting to CVAT at {host}...")
    client = make_client(host=host, credentials=(username, password))
    print(f"✅ Connected as {username}")
    
    # Check if project exists
    print("\n📁 Setting up project...")
    projects = client.projects.list()
    project = None
    for proj in projects:
        if proj.name == "Buffelgrass Detection":
            project = proj
            print(f"✅ Found existing project (ID: {project.id})")
            break
    
    if not project:
        # Create project with labels
        print("Creating new project: Buffelgrass Detection")
        project = client.projects.create(
            spec={
                "name": "Buffelgrass Detection",
                "labels": [
                    {
                        "name": "Buffelgrass",
                        "color": "#00ff00",  # Green
                        "attributes": []
                    }
                ]
            }
        )
        print(f"✅ Created project (ID: {project.id})")
    
    # Create tasks for each folder
    print(f"\n📋 Creating {num_folders} tasks...")
    
    for i in range(1, num_folders + 1):
        folder_num = f"{i:02d}"
        task_name = f"Tumamoc Set {folder_num}"
        folder_path = Path(image_base_dir) / folder_num
        
        # Check if folder exists
        if not folder_path.exists():
            print(f"⚠️  Skipping {folder_num}: folder not found at {folder_path}")
            continue
        
        # Check if task already exists
        tasks = client.tasks.list()
        task_exists = any(t.name == task_name for t in tasks)
        
        if task_exists:
            print(f"✅ Task '{task_name}' already exists")
            continue
        
        # Count images in folder
        image_files = list(folder_path.glob("*.png"))
        if not image_files:
            print(f"⚠️  Skipping {folder_num}: no PNG images found")
            continue
        
        print(f"   [{i}/{num_folders}] Creating '{task_name}' with {len(image_files)} images...")
        
        try:
            # Create task
            task = client.tasks.create(
                spec={
                    "name": task_name,
                    "project_id": project.id,
                    "subset": "train"
                },
                resource_type=ResourceType.LOCAL,
                resources=[str(f) for f in image_files],
            )
            print(f"        ✓ Created task (ID: {task.id})")
            
        except Exception as e:
            print(f"        ✗ Failed: {e}")
            continue
    
    print("\n✅ Setup complete!")
    print(f"\n📊 Project Summary:")
    print(f"   Project: Buffelgrass Detection")
    print(f"   URL: {host}/projects/{project.id}")
    print(f"\n🎨 Next Steps:")
    print(f"   1. Open CVAT: {host}")
    print(f"   2. Go to Tasks to see all created tasks")
    print(f"   3. Click 'Open' on any task to start annotating")
    print(f"   4. Assign tasks to different annotators if multi-person workflow")
    print(f"\n💾 When done:")
    print(f"   - Export annotations: COCO 1.0 format")
    print(f"   - Merge using: python cvat/merge-coco-annotations.py")
    

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Setup CVAT project with multiple tasks for buffelgrass annotation"
    )
    parser.add_argument("--host", required=True, help="CVAT server URL (e.g., http://35.203.139.174:8080)")
    parser.add_argument("--username", required=True, help="CVAT username")
    parser.add_argument("--password", required=True, help="CVAT password")
    parser.add_argument("--image-dir", default="/mnt/cvat-data/training_chips", 
                       help="Base directory with folders 01-10 (on VM)")
    parser.add_argument("--num-folders", type=int, default=10,
                       help="Number of folders to process (1-10)")
    
    args = parser.parse_args()
    
    setup_buffelgrass_project(
        host=args.host,
        username=args.username,
        password=args.password,
        image_base_dir=args.image_dir,
        num_folders=args.num_folders
    )

