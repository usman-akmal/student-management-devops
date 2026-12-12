   from flask import Flask, jsonify, request

   app = Flask(__name__)
   students = []

   @app.route('/students', methods=['GET'])
   def get_students():
       return jsonify(students)

   @app.route('/students', methods=['POST'])
   def add_student():
       data = request.json
       students.append(data)
       return jsonify({"message": "Student added", "student": data}), 201

   @app.route('/students/<int:student_id>', methods=['DELETE'])
   def delete_student(student_id):
       if student_id < len(students):
           removed = students.pop(student_id)
           return jsonify({"message": "Student deleted", "student": removed})
       return jsonify({"error": "Not found"}), 404

   if __name__ == '__main__':
       app.run(host='0.0.0.0', port=5000)