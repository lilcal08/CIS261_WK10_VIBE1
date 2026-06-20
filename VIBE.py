#!/usr/bin/env python3
"""
Student Grade Calculator

Features:
- Add new student records (name, ID, three test scores)
- Calculate averages and letter grades automatically
- Display all students in a formatted table
- Class statistics (highest, lowest, class average)
- Search for a student by name (case-insensitive)
- Save/load records to/from 'student_grades.txt' (pipe-delimited)
- Exit by entering ESC (type ESC and press Enter) or choose Exit

Data structure: Option B - use a `Student` class
File format: name|id|test1|test2|test3|average|grade
"""

from dataclasses import dataclass
from typing import List
import os
import sys

FILENAME = "student_grades.txt"


@dataclass
class Student:
	name: str
	id: str
	test1: float
	test2: float
	test3: float
	average: float = 0.0
	grade: str = ""

	def calculate(self):
		self.average = round((self.test1 + self.test2 + self.test3) / 3.0, 2)
		self.grade = determine_grade(self.average)

	def to_record(self) -> str:
		return f"{self.name}|{self.id}|{self.test1:.2f}|{self.test2:.2f}|{self.test3:.2f}|{self.average:.2f}|{self.grade}"

	@staticmethod
	def from_record(line: str):
		parts = line.strip().split("|")
		if len(parts) != 7:
			raise ValueError("Invalid record format")
		name, sid, t1, t2, t3, avg, grade = parts
		s = Student(name=name, id=sid, test1=float(t1), test2=float(t2), test3=float(t3), average=float(avg), grade=grade)
		return s


def determine_grade(avg: float) -> str:
	if avg >= 90:
		return "A"
	if avg >= 80:
		return "B"
	if avg >= 70:
		return "C"
	if avg >= 60:
		return "D"
	return "F"


def load_records(filename: str) -> List[Student]:
	students: List[Student] = []
	if not os.path.exists(filename):
		return students
	try:
		with open(filename, "r", encoding="utf-8") as f:
			for line in f:
				line = line.strip()
				if not line:
					continue
				try:
					s = Student.from_record(line)
					students.append(s)
				except Exception:
					# skip malformed lines but continue
					print(f"Warning: skipping malformed record: {line}")
	except Exception as e:
		print(f"Error loading records from {filename}: {e}")
	return students


def save_records(filename: str, students: List[Student]):
	try:
		with open(filename, "w", encoding="utf-8") as f:
			for s in students:
				f.write(s.to_record() + "\n")
		print(f"Saved {len(students)} records to {filename}.")
	except Exception as e:
		print(f"Error saving records to {filename}: {e}")


def input_float(prompt: str) -> float:
	while True:
		val = input(prompt).strip()
		if val.upper() == "ESC":
			raise KeyboardInterrupt
		try:
			f = float(val)
			return f
		except ValueError:
			print("Please enter a valid number (or type ESC to cancel).")


def add_student(students: List[Student]):
	try:
		while True:
			name = input("Enter student name (or type ESC to cancel): ").strip()
			if name.upper() == "ESC":
				return
			sid = input("Enter student ID: ").strip()
			if sid.upper() == "ESC":
				return
			try:
				t1 = input_float("Enter Test 1 score: ")
				t2 = input_float("Enter Test 2 score: ")
				t3 = input_float("Enter Test 3 score: ")
			except KeyboardInterrupt:
				print("Add student cancelled.")
				return

			s = Student(name=name, id=sid, test1=t1, test2=t2, test3=t3)
			s.calculate()
			students.append(s)
			print(f"Added: {s.name} | ID: {s.id} | Avg: {s.average:.2f} | Grade: {s.grade}")

			more = input("Add another student? (Y/n): ").strip().lower()
			if more == "n":
				return
	except KeyboardInterrupt:
		print("Operation interrupted.")
		return


def display_students(students: List[Student]):
	if not students:
		print("No student records to display.")
		return
	widths = (20, 10, 8, 8, 8, 8, 6)
	header = f"{ 'Name':{widths[0]} } { 'ID':{widths[1]} } { 'Test1':{widths[2]} } { 'Test2':{widths[3]} } { 'Test3':{widths[4]} } { 'Average':{widths[5]} } { 'Grade':{widths[6]} }"
	print(header)
	print("-" * (sum(widths) + 6))
	for s in students:
		print(f"{s.name:{widths[0]}} {s.id:{widths[1]}} {s.test1:>{widths[2]}.2f} {s.test2:>{widths[3]}.2f} {s.test3:>{widths[4]}.2f} {s.average:>{widths[5]}.2f} {s.grade:>{widths[6]}}")


def class_statistics(students: List[Student]):
	if not students:
		print("No records for statistics.")
		return
	avgs = [s.average for s in students]
	highest = max(avgs)
	lowest = min(avgs)
	class_avg = round(sum(avgs) / len(avgs), 2)
	top_students = [s for s in students if s.average == highest]
	low_students = [s for s in students if s.average == lowest]

	print(f"Class average: {class_avg:.2f}")
	print(f"Highest average: {highest:.2f} - {', '.join([t.name for t in top_students])}")
	print(f"Lowest average: {lowest:.2f} - {', '.join([t.name for t in low_students])}")


def search_student(students: List[Student]):
	q = input("Enter name to search (case-insensitive, or type ESC to cancel): ").strip()
	if q.upper() == "ESC":
		return
	qlow = q.lower()
	found = [s for s in students if qlow in s.name.lower()]
	if not found:
		print("No matching students found.")
		return
	display_students(found)


def main():
	print("Student Grade Calculator")
	print("Loading records from file...")
	students = load_records(FILENAME)
	print(f"Loaded {len(students)} records.")

	menu = (
		"(1) Add student",
		"(2) Display all students",
		"(3) Search by name",
		"(4) Class statistics",
		"(5) Save records",
		"(6) Exit (or type ESC)",
	)

	while True:
		print()
		for item in menu:
			print(item)
		choice = input("Choose an option: ").strip()
		if not choice:
			continue
		if choice.upper() == "ESC":
			print("Exiting and saving records...")
			save_records(FILENAME, students)
			break
		if choice == "1":
			add_student(students)
		elif choice == "2":
			display_students(students)
		elif choice == "3":
			search_student(students)
		elif choice == "4":
			class_statistics(students)
		elif choice == "5":
			save_records(FILENAME, students)
		elif choice == "6":
			print("Exiting and saving records...")
			save_records(FILENAME, students)
			break
		else:
			print("Invalid choice. Enter 1-6 or type ESC to exit.")


if __name__ == "__main__":
	try:
		main()
	except KeyboardInterrupt:
		print("\nInterrupted. Saving records before exit...")
		try:
			students  # type: ignore
		except NameError:
			students = []
		save_records(FILENAME, students)
		sys.exit(0)
