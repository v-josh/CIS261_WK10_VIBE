#Joshua Vang
#CIS261
#VIBE Coding

from dataclasses import dataclass
import os
import sys


FILE_NAME = "student_grades.txt"


def print_header(title: str) -> None:
    width = max(30, len(title) + 4)
    border = "=" * width
    print(f"\n{border}\n{title.center(width)}\n{border}")


@dataclass
class Student:
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str

    @classmethod
    def from_scores(
        cls, name: str, student_id: str, scores: tuple[float, float, float]
    ) -> "Student":
        average = sum(scores) / len(scores)
        if average >= 90:
            grade = "A"
        elif average >= 80:
            grade = "B"
        elif average >= 70:
            grade = "C"
        elif average >= 60:
            grade = "D"
        else:
            grade = "F"
        return cls(name, student_id, *scores, average, grade)


def load_students() -> list[Student]:
    students = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                try:
                    name, student_id = fields[:2]
                    scores = (
                        float(fields[2]),
                        float(fields[3]),
                        float(fields[4]),
                    )
                    if not all(0 <= score <= 100 for score in scores):
                        raise ValueError("Scores must be between 0 and 100.")
                    student = Student.from_scores(name, student_id, scores)
                    students.append(student)
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
    except FileNotFoundError:
        return students
    except OSError as error:
        print(f"Could not load student records: {error}")
    return students


def save_students(students: list[Student]) -> None:
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.id}|{student.test1:.2f}|"
                    f"{student.test2:.2f}|{student.test3:.2f}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
        print(f"Student records saved to {FILE_NAME}.")
    except OSError as error:
        print(f"Could not save student records: {error}")


def prompt_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be empty.")
        elif "|" in value or "\n" in value or "\r" in value:
            print("The | character is not allowed.")
        else:
            return value


def prompt_score(test_number: int) -> float:
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Please enter a valid number.")


def add_student(students: list[Student]) -> None:
    name = prompt_text("Name: ")
    student_id = prompt_text("Student ID: ")
    scores = (prompt_score(1), prompt_score(2), prompt_score(3))
    student = Student.from_scores(name, student_id, scores)
    students.append(student)
    print(f"Added {student.name}: average {student.average:.2f}, grade {student.grade}.")


def display_students(students: list[Student]) -> None:
    if not students:
        print("\nNo student records to display.")
        return

    print_header("STUDENT RECORDS")
    print(
        f"\n{'Name':<22} {'ID':<14} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>6}"
    )
    print("-" * 81)
    for student in students:
        print(
            f"{student.name:<22} {student.id:<14} "
            f"{student.test1:>8.2f} {student.test2:>8.2f} "
            f"{student.test3:>8.2f} {student.average:>9.2f} "
            f"{student.grade:>6}"
        )


def display_statistics(students: list[Student]) -> None:
    if not students:
        print("\nNo student records are available for statistics.")
        return

    highest = max(students, key=lambda student: student.average)
    lowest = min(students, key=lambda student: student.average)
    class_average = sum(student.average for student in students) / len(students)
    print(f"\nHighest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")
    print("\nGrade distribution:")
    grade_order = ("A", "B", "C", "D", "F")
    grade_counts = {
        grade: sum(student.grade == grade for student in students)
        for grade in grade_order
    }
    for grade in sorted(
        grade_order,
        key=lambda item: (-grade_counts[item], grade_order.index(item)),
    ):
        count = grade_counts[grade]
        if count:
            percentage = count / len(students) * 100
            print(f"{grade}: {count} student(s) ({percentage:.1f}%)")


def search_student(students: list[Student]) -> None:
    name = input("\nEnter the student name to search for: ").strip()
    if not name:
        print("Please enter a name to search for.")
        return
    matches = [student for student in students if name.casefold() in student.name.casefold()]
    if not matches:
        print("No matching students found.")
        return

    display_students(matches)


def read_menu_choice() -> str:
    prompt = "Choose an option (or press ESC): "
    if not sys.stdin.isatty():
        return input(prompt).strip()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        first_key = msvcrt.getwch()
    else:
        import termios

        file_descriptor = sys.stdin.fileno()
        old_settings = termios.tcgetattr(file_descriptor)
        new_settings = termios.tcgetattr(file_descriptor)
        new_settings[3] &= ~(termios.ICANON | termios.ECHO)
        new_settings[6][termios.VMIN] = 1
        new_settings[6][termios.VTIME] = 0
        try:
            termios.tcsetattr(file_descriptor, termios.TCSANOW, new_settings)
            first_key = os.read(file_descriptor, 1).decode(errors="replace")
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSANOW, old_settings)

    if first_key == "\x1b":
        print()
        return "\x1b"
    if first_key in {"\r", "\n"}:
        print()
        return ""

    print(first_key, end="", flush=True)
    return (first_key + input()).strip()


def main() -> None:
    print_header("STUDENT GRADE CALCULATOR")
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")

    while True:
        print_header("MAIN MENU")
        print(
            "\nStudent Grade Calculator"
            "\n1. Add student"
            "\n2. Display all students"
            "\n3. Search by Name"
            "\n4. View Class Statistics"
            "\n5. Save and exit"
            "\nPress the ESC key to save and exit"
        )
        choice = read_menu_choice()

        if choice in {"5", "\x1b"}:
            print_header("SAVE AND EXIT")
            save_students(students)
            print("Goodbye!")
            break
        if choice == "1":
            print_header("ADD STUDENT")
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            print_header("SEARCH BY NAME")
            search_student(students)
        elif choice == "4":
            print_header("CLASS STATISTICS")
            display_statistics(students)
        else:
            print("Please choose 1-5 OR press ESC to exit")


if __name__ == "__main__":
    main()
