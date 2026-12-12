import csv
import json
from pathlib import Path

DATA_FILE = Path("students.json")
CSV_EXPORT = Path("students_export.csv")


def load_records() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"Warning: Could not read {DATA_FILE} ({e}). Starting fresh.")
        return []


def save_records(records: list[dict]) -> None:
    try:
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(records, f, indent=4)
    except OSError as e:
        print(f"Error saving data: {e}")


def export_to_csv(records: list[dict]) -> None:
    if not records:
        print("No records to export.")
        return
    try:
        with CSV_EXPORT.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "name", "course", "gpa"])
            writer.writeheader()
            writer.writerows(records)
        print(f"Exported {len(records)} records to {CSV_EXPORT}.")
    except OSError as e:
        print(f"Error exporting CSV: {e}")


def get_valid_gpa(prompt: str = "GPA (0.0 - 4.0): ") -> float:
    while True:
        try:
            gpa = float(input(prompt))
            if 0.0 <= gpa <= 4.0:
                return round(gpa, 2)
            print("GPA must be between 0.0 and 4.0.")
        except ValueError:
            print("Please enter a valid number.")


def create_student(records: list[dict]) -> None:
    new_id = max((s["id"] for s in records), default=0) + 1
    name = input("Name: ").strip()
    course = input("Course: ").strip()
    if not name or not course:
        print("Name and course cannot be empty.")
        return
    gpa = get_valid_gpa()
    records.append({"id": new_id, "name": name, "course": course, "gpa": gpa})
    save_records(records)
    print(f"Added student #{new_id}: {name}")


def read_students(records: list[dict]) -> None:
    if not records:
        print("No student records found.")
        return
    sorted_records = sorted(records, key=lambda s: s["gpa"], reverse=True)
    print(f"\n{'ID':<5} {'Name':<20} {'Course':<15} {'GPA':<5}")
    print("-" * 48)
    for s in sorted_records:
        print(f"{s['id']:<5} {s['name']:<20} {s['course']:<15} {s['gpa']:<5.2f}")


def search_students(records: list[dict]) -> None:
    query = input("Search by name or course: ").strip().lower()
    matches = [
        s for s in records
        if query in s["name"].lower() or query in s["course"].lower()
    ]
    read_students(matches)


def update_student(records: list[dict]) -> None:
    try:
        target_id = int(input("Enter Student ID to update: "))
    except ValueError:
        print("ID must be an integer.")
        return

    student = next((s for s in records if s["id"] == target_id), None)
    if not student:
        print(f"No student found with ID {target_id}.")
        return

    name = input(f"Name [{student['name']}]: ").strip()
    course = input(f"Course [{student['course']}]: ").strip()
    update_gpa = input(f"Update GPA (current {student['gpa']})? (y/n): ").strip().lower()

    if name:
        student["name"] = name
    if course:
        student["course"] = course
    if update_gpa == "y":
        student["gpa"] = get_valid_gpa()

    save_records(records)
    print(f"Updated student #{target_id}.")


def delete_student(records: list[dict]) -> list[dict]:
    try:
        target_id = int(input("Enter Student ID to delete: "))
    except ValueError:
        print("ID must be an integer.")
        return records

    updated = [s for s in records if s["id"] != target_id]
    if len(updated) == len(records):
        print(f"No student found with ID {target_id}.")
    else:
        save_records(updated)
        print(f"Deleted student #{target_id}.")
    return updated


def main() -> None:
    records = load_records()
    menu = (
        "\n--- Student Record Management ---\n"
        "1. Add Student\n"
        "2. View All Students (Sorted by GPA)\n"
        "3. Search Students\n"
        "4. Update Student\n"
        "5. Delete Student\n"
        "6. Export to CSV\n"
        "7. Exit\n"
    )
    while True:
        print(menu)
        choice = input("Choose an option (1-7): ").strip()
        if choice == "1":
            create_student(records)
        elif choice == "2":
            read_students(records)
        elif choice == "3":
            search_students(records)
        elif choice == "4":
            update_student(records)
        elif choice == "5":
            records = delete_student(records)
        elif choice == "6":
            export_to_csv(records)
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Choose 1-7.")


if __name__ == "__main__":
    main()