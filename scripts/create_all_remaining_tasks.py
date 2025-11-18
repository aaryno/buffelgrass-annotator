#!/usr/bin/env python3
"""
Create all remaining CVAT tasks on the VM with progress tracking.
Run this script ON the CVAT VM.

Usage:
    python3 create_all_remaining_tasks.py
"""

import time
from pathlib import Path

from cvat_sdk import make_client
from cvat_sdk.core.proxies.tasks import ResourceType


# Task configuration: (group, assignee, expected_chips)
TASKS_TO_CREATE = [
    # Aaryn's tasks (ah already created as task 28)
    ("bt", "aaryno", 62),
    ("dx", "aaryno", 50),
    ("ej", "aaryno", 49),
    ("ev", "aaryno", 59),
    
    # Kim's tasks
    ("gx", "kim", 53),
    ("il", "kim", 57),
    ("kg", "kim", 56),
    ("lt", "kim", 68),
    ("ni", "kim", 40),
    
    # Stephen's tasks
    ("pd", "stephen", 36),
    ("ra", "stephen", 52),
    ("rb", "stephen", 51),
    ("tr", "stephen", 56),
    ("vc", "stephen", 38),
    
    # Kaitlyn's tasks
    ("vq", "kaitlyn", 54),
    ("vt", "kaitlyn", 51),
    ("wk", "kaitlyn", 45),
    ("xi", "kaitlyn", 55),
    ("yo", "kaitlyn", 55),
]

CVAT_URL = "http://35.203.139.174:8080"
ADMIN_USER = "aaryno"
ADMIN_PASS = "1976Weather1!"
PROJECT_ID = 2


def get_assignee_name_display(assignee: str) -> str:
    """Convert username to display name for task titles."""
    return {
        "aaryno": "Aaryn",
        "kim": "Kim",
        "stephen": "Stephen",
        "kaitlyn": "Kaitlyn",
    }.get(assignee, assignee.title())


def create_single_task(client, group: str, assignee: str, expected_chips: int) -> tuple[bool, int, str]:
    """
    Create a single task.
    
    Returns:
        (success: bool, task_id: int, message: str)
    """
    # Find images
    image_dir = Path(f"/mnt/cvat-data/training_chips/{group}")
    if not image_dir.exists():
        return False, 0, f"Directory not found: {image_dir}"
    
    image_files = sorted(image_dir.glob("*.png"))
    if not image_files:
        return False, 0, f"No images found in {image_dir}"
    
    if len(image_files) != expected_chips:
        print(f"   ⚠️  Warning: Found {len(image_files)} images, expected {expected_chips}")
    
    # Get assignee user
    try:
        users = client.users.list()
        assignee_user = None
        for user in users:
            if user.username == assignee:
                assignee_user = user
                break
        
        if assignee_user is None:
            return False, 0, f"User '{assignee}' not found"
    except Exception as e:
        return False, 0, f"Failed to get users: {e}"
    
    # Create task name
    display_name = get_assignee_name_display(assignee)
    task_name = f"{display_name} - {group.upper()}"
    
    # Create task
    try:
        task = client.tasks.create_from_data(
            spec={
                "name": task_name,
                "project_id": PROJECT_ID,
                "assignee_id": assignee_user.id,
            },
            resource_type=ResourceType.LOCAL,
            resources=[str(f) for f in image_files],
            data_params={
                "image_quality": 70,
                "chunk_size": 72,
            },
        )
        
        # Wait for task to be ready
        max_wait = 180  # 3 minutes
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            task.fetch()
            if hasattr(task, 'status'):
                status = task.status.value if hasattr(task.status, 'value') else str(task.status)
                if status == 'completed':
                    return True, task.id, f"Created with {len(image_files)} images"
                elif status == 'failed':
                    return False, task.id, "Task creation failed"
            time.sleep(2)
        
        return True, task.id, f"Created (still processing in background)"
        
    except Exception as e:
        return False, 0, f"Failed to create task: {e}"


def main():
    print("="*80)
    print("CREATING ALL REMAINING CVAT TASKS")
    print("="*80)
    print(f"Total tasks to create: {len(TASKS_TO_CREATE)}")
    print(f"CVAT URL: {CVAT_URL}")
    print()
    
    # Connect to CVAT
    print("🔌 Connecting to CVAT...")
    try:
        client = make_client(CVAT_URL, credentials=(ADMIN_USER, ADMIN_PASS))
        print(f"✅ Connected as {ADMIN_USER}\n")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return 1
    
    # Create tasks
    results = []
    successful = 0
    failed = 0
    
    for idx, (group, assignee, expected_chips) in enumerate(TASKS_TO_CREATE, 1):
        display_name = get_assignee_name_display(assignee)
        task_name = f"{display_name} - {group.upper()}"
        
        print(f"[{idx:2d}/{len(TASKS_TO_CREATE)}] Creating: {task_name}")
        print(f"        Group: {group}, Assignee: {assignee}, Expected: {expected_chips} chips")
        
        success, task_id, message = create_single_task(client, group, assignee, expected_chips)
        
        if success:
            print(f"        ✅ Task {task_id}: {message}")
            successful += 1
        else:
            print(f"        ❌ Failed: {message}")
            failed += 1
        
        results.append({
            "group": group,
            "assignee": assignee,
            "task_name": task_name,
            "success": success,
            "task_id": task_id,
            "message": message,
        })
        
        print()
        
        # Small delay between tasks to avoid overloading
        if idx < len(TASKS_TO_CREATE):
            time.sleep(2)
    
    # Summary
    print("="*80)
    print("SUMMARY")
    print("="*80)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {len(TASKS_TO_CREATE)}")
    print()
    
    if successful > 0:
        print("✅ Successfully created tasks:")
        for result in results:
            if result["success"]:
                print(f"   - Task {result['task_id']:2d}: {result['task_name']} ({result['message']})")
    
    if failed > 0:
        print()
        print("❌ Failed tasks:")
        for result in results:
            if not result["success"]:
                print(f"   - {result['task_name']}: {result['message']}")
    
    print()
    print("="*80)
    print("NEXT STEPS:")
    print("="*80)
    print("1. Visit http://35.203.139.174:8080/tasks")
    print("2. Verify all tasks appear with correct image counts")
    print("3. Test annotation interface on a few tasks")
    print("4. Share credentials with annotators!")
    print()
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())

