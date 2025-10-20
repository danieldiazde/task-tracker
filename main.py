
import datetime
import os
import json
import sys
from json import JSONDecodeError
FILE = 'tasks.json'
Allowed_status = {"todo", "in-progress", "done"}
def now_iso():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def load_tasks():
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, 'r') as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (JSONDecodeError, ValueError):
        return []
    
def save_tasks(tasks):
    with open(FILE, 'w', encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

def id_maker(tasks):
    if not tasks:
        return 1
    max_id = max(task.get("id", 0) for task in tasks)
    return max_id + 1

def find_task(tasks, tid):
    for task in tasks:
        if task.get("id") == tid:
            return task
    return None

#_________________
#Commands

def update_task(tid, new_description):
    try:
        tid = int(tid)
    except ValueError:
        print("Error")
        return
    tasks = load_tasks()
    task = find_task(tasks,tid)
    if not task:
        print(f'Task with id {tid} not found')
        return
    task["description"] = new_description
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f'Task{tid} saved succesfully')

def add_task(description):
    description = description.strip()
    if not description:
        print('Description needed')
        return
    tasks = load_tasks()
    tid = id_maker(tasks)
    now = now_iso()
    new_task = {
        "id": tid,
        "description": description,
        "status": "todo",
        "createdAt": now,
        "updatedAt": now
    }
    tasks.append(new_task)
    save_tasks(tasks)
    print(f'Task {description} added successfully')

def delete_task(tid):
    try:
        tid = int(tid)
    except ValueError:
        print('Error')
        return
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t.get("id") != tid]
    if len(new_tasks) == len(tasks):
        print(f'Task with id {tid} not found')
        return
    save_tasks(new_tasks)
    print(f'Task with id {tid} deleted!')

def mark_task(tid, status):
    try:
        tid = int(tid)
    except ValueError:
        print("Error: id must be an integer.")
        return
    st = status.lower()
    if st not in Allowed_status:
        print("Status must be one of: todo, in-progress, done")
        return
    tasks = load_tasks()
    task = find_task(tasks, tid)
    if not task:
        print(f"Task with ID {tid} not found.")
        return
    task["status"] = st
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f"Task {tid} marked as {st}.")

def list_tasks(filter_status=None):
    tasks = load_tasks()
    if filter_status:
        fs = filter_status.lower()
        if fs not in Allowed_status:
            print(f'Status must be one of {Allowed_status}')
            return
        tasks = [t for t in tasks if t.get("status") == fs]

    if not tasks:
        print('No tasks found')
        return
    
    tasks_sorted = sorted(tasks, key = lambda x: x.get("id", 0))
    for t in tasks_sorted:
        print(f"{t['id']}. [{t['status']}] {t['description']}")
        print(f"    created: {t['createdAt']}  updated: {t['updatedAt']}")


def main(argv):
    if len(argv)<2:
        return
    
    command = argv[1].lower()

    if command == 'add':
        if len(argv)<3:
            print('Error')
            return
        description = ' '.join(argv[2:]).strip()
        add_task(description)
    
    elif command =='update':
        if len(argv)<4:
            print('Error')
            return
        new_description = ' '.join(argv[3:]).strip()
        update_task(argv[2], new_description)

    elif command == 'delete':
        if len(argv) != 3:
            print('Error')
            return
        delete_task(argv[2])
        
    elif command == 'list':
        if len(argv) == 3:
            list_tasks(argv[2])
        else:
            list_tasks()
    
    elif command in ('mark-in-progress', 'mark_in_progress'):
        if len(argv) !=3:
            print("Error")
            return
        mark_task(argv[2], "in-progress")
    
    elif command in ("mark-done", "mark_done"):
        if len(argv) !=3:
            print("Error")
            return
        mark_task(argv[2], "done")
    
    else:
        print(f'Unknown command {command}')


if __name__ =='__main__':
    main(sys.argv)