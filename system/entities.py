# cypher/entities.py
TOTAL_SLOTS = 30

class Lab:
    def __init__(self, lab_id, capacity):
        self.lab_id = lab_id
        self.capacity = capacity

class ClassInfo:
    def __init__(self, class_id, student_count):
        self.class_id = class_id
        self.student_count = student_count

class Teacher:
    def __init__(self, teacher_id):
        self.teacher_id = teacher_id
        self.available_slots = [1] * TOTAL_SLOTS

class Application:
    def __init__(self, app_id, class_id, teacher_id):
        self.app_id = app_id
        self.class_id = class_id
        self.teacher_id = teacher_id
        self.assigned_slot = -1
        self.assigned_lab = None
        self.priority_score = 0
        self.preferred_slot = -1
        self.fail_reason = ""
        # -1代表还没排上课，0-19代表排在第几节课