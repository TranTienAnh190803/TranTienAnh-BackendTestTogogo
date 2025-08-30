from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("POSTGRESQL")

db = SQLAlchemy(app)


class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    position = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    work_shift = db.relationship("WorkShift", back_populates="employee")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "position": self.position,
            "department": self.department,
            "start_date": self.start_date
        }


class WorkShift(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employee.id"))
    work_day = db.Column(db.Date, nullable=True)
    shift = db.Column(db.Enum("morning", "afternoon",
                      "full_day", name="shift"), nullable=True)
    employee = db.relationship("Employee", back_populates="work_shift")

    def to_dict(self):
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "work_day": self.work_day,
            "shift": self.shift
        }


with app.app_context():
    db.create_all()


# Bài 1
@app.post("/add_employee")
def add_employee():
    try:
        data = request.get_json()
        new_employee = Employee(**data)
        db.session.add(new_employee)
        db.session.commit()
        return jsonify({"message": "Add Employee Successfully", "Employee": new_employee.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


# Bài 2
@app.get("/employees")
def get_employee_by_department():
    try:
        searched_department = request.args.get("department")
        employees = db.session.query(Employee).filter_by(
            department=searched_department).all()
        if employees:
            searched_employees = [employee.to_dict() for employee in employees]
            return jsonify({"employees": searched_employees}), 200
        return jsonify({"message": "There is no employee"}), 200
    except Exception as e:
        return jsonify({"message": str(e)}), 500


# Bài 3
@app.post("/update_work_date")
def update_work_date():
    try:
        data = request.get_json()
        selected_employee = db.session.query(Employee).filter_by(
            id=data["employee_id"]).first()

        if not selected_employee:
            return jsonify({"message": "Employee Not Found"}), 404

        work_shift = db.session.query(WorkShift).filter_by(
            employee=selected_employee, work_day=data["work_day"]).first()
        if not work_shift:
            new_shift = WorkShift(**data)
            db.session.add(new_shift)
            db.session.commit()
            return jsonify({"message": "New Shift Has Been Added", "Added Shift": new_shift.to_dict()}), 201
        else:
            work_shift.shift = data["shift"]
            db.session.commit()
            return jsonify({"message": "Shift Has Been Updated", "Updated Shift": work_shift.to_dict()}), 200
    except Exception as e:
        return jsonify({"message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
