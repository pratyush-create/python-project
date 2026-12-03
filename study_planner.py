import csv
import os
from datetime import datetime, date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "study_tasks.csv")

COLUMNS = ["title", "subject", "deadline", "priority", "status"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]

DATE_FORMAT = "%Y-%m-%d"


def parse_date(text):
    """Return a date object, or None if the text is not a valid YYYY-MM-DD date."""
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except (ValueError, TypeError):
        return None


def is_overdue(task, today):
    """A task is overdue if it is not completed and its deadline has passed."""
    if task["status"] == "Completed":
        return False
    due = parse_date(task["deadline"])
    return due is not None and due < today


def load_tasks():
    """Read tasks from the CSV file if it exists, filling in safe defaults."""
    tasks = []
    if not os.path.exists(FILE_NAME):
        return tasks

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            title = (row.get("title") or "").strip()
            if not title:
                continue

            priority = row.get("priority") or "Medium"
            status = row.get("status") or "Pending"
            tasks.append({
                "title": title,
                "subject": row.get("subject") or "General",
                "deadline": row.get("deadline") or "",
                "priority": priority if priority in PRIORITIES else "Medium",
                "status": status if status in STATUSES else "Pending",
            })
    return tasks


def save_tasks(tasks):
    """Write all tasks to the CSV file."""
    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(tasks)


def ask_valid_date():
    """Keep asking until the user enters a valid YYYY-MM-DD date."""
    while True:
        text = input("Deadline (YYYY-MM-DD): ").strip()
        if parse_date(text):
            return text
        print("Please enter a valid date like 2026-12-05.")


def ask_choice(label, options):
    """Show numbered options and return the chosen one."""
    while True:
        print(label)
        for i, item in enumerate(options, start=1):
            print(f"  {i}. {item}")
        pick = input("Choose number: ").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(options):
            return options[int(pick) - 1]
        print("Invalid choice. Try again.")


def ask_task_number(tasks, action):
    """Ask for a task number and return its index, or None if invalid."""
    num = input(f"\nEnter task number to {action}: ").strip()
    if not num.isdigit() or not (1 <= int(num) <= len(tasks)):
        print("Invalid task number.")
        return None
    return int(num) - 1


def show_tasks(tasks):
    """Print all tasks with their task number, tagging overdue ones."""
    if not tasks:
        print("\nNo tasks found.")
        return

    today = date.today()
    print("\n--- Your Tasks ---")
    for i, t in enumerate(tasks, start=1):
        tag = "  [OVERDUE]" if is_overdue(t, today) else ""
        print(
            f"{i}. {t['title']} | {t['subject']} | Due: {t['deadline']} | "
            f"Priority: {t['priority']} | Status: {t['status']}{tag}"
        )


def add_task(tasks):
    """Add a new task to the list and save."""
    print("\n--- Add Task ---")
    title = input("Task title: ").strip()
    while not title:
        print("Title cannot be empty.")
        title = input("Task title: ").strip()

    subject = input("Subject: ").strip() or "General"
    deadline = ask_valid_date()
    priority = ask_choice("Priority:", PRIORITIES)
    status = ask_choice("Status:", STATUSES)

    tasks.append({
        "title": title,
        "subject": subject,
        "deadline": deadline,
        "priority": priority,
        "status": status,
    })
    save_tasks(tasks)
    print("Task added and saved!")


def update_status(tasks):
    """Change the status of an existing task."""
    show_tasks(tasks)
    if not tasks:
        return

    index = ask_task_number(tasks, "update status")
    if index is None:
        return

    task = tasks[index]
    task["status"] = ask_choice(f"New status for '{task['title']}':", STATUSES)
    save_tasks(tasks)
    print("Status updated!")


def delete_task(tasks):
    """Delete a task by number."""
    show_tasks(tasks)
    if not tasks:
        return

    index = ask_task_number(tasks, "delete")
    if index is None:
        return

    removed = tasks.pop(index)
    save_tasks(tasks)
    print(f"Deleted '{removed['title']}'.")


def show_summary(tasks):
    """Completion %, overdue count, and unfinished tasks in priority order."""
    print("\n--- Study Summary ---")
    if not tasks:
        print("No tasks to summarize.")
        return

    today = date.today()
    total = len(tasks)
    completed = sum(1 for t in tasks if t["status"] == "Completed")
    overdue = sum(1 for t in tasks if is_overdue(t, today))
    percent = (completed / total) * 100

    print(f"Total Tasks: {total}")
    print(f"Completed: {completed} ({percent:.1f}%)")
    print(f"Overdue (not completed): {overdue}")

    priority_rank = {name: rank for rank, name in enumerate(PRIORITIES, start=1)}
    unfinished = [t for t in tasks if t["status"] != "Completed"]
    unfinished.sort(key=lambda t: (
        priority_rank.get(t["priority"], len(PRIORITIES) + 1),
        parse_date(t["deadline"]) or date.max,
    ))

    print("\nWhat to Do Next (High Priority & Earlier Deadlines First):")
    if not unfinished:
        print("  All tasks are completed!")
    else:
        for t in unfinished:
            tag = " [OVERDUE]" if is_overdue(t, today) else ""
            print(f"  - [{t['priority']}] {t['title']} ({t['subject']}) - Due {t['deadline']}{tag}")


def main():
    """Main menu loop."""
    tasks = load_tasks()

    while True:
        print("\n=== Student Study Planner ===")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Update Task Status")
        print("4. Delete Task")
        print("5. Progress & Priority Summary")
        print("6. Exit")

        choice = input("Enter choice (1-6): ").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            show_tasks(tasks)
        elif choice == "3":
            update_status(tasks)
        elif choice == "4":
            delete_task(tasks)
        elif choice == "5":
            show_summary(tasks)
        elif choice == "6":
            print("Goodbye! Progress saved.")
            break
        else:
            print("Please enter a number from 1 to 6.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting. Your tasks are already saved.")
