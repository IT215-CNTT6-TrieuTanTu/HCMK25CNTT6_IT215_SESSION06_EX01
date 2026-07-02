from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class Course(BaseModel):
    code: str
    name: str
    duration: int
    fee: float

@app.post("/courses")
def create_course(course: Course):
    if course.name == "":
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be > 0")
    if course.fee < 0:
        raise HTTPException(status_code=400, detail="Fee must be >= 0")

    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")

    new_id = 0
    for c in courses:
        if c["id"] > new_id:
            new_id = c["id"]
    new_id = new_id + 1

    new_course = {
        "id": new_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses.append(new_course)
    
    return new_course

@app.get("/courses")
def get_courses(keyword: Optional[str] = None, min_fee: Optional[float] = None, max_fee: Optional[float] = None):
    result = []
    
    for c in courses:
        match = True
        
        if keyword is not None:
            kw = keyword.lower()
            name_lower = c["name"].lower()
            code_lower = c["code"].lower()
            if kw not in name_lower and kw not in code_lower:
                match = False
                
        if min_fee is not None:
            if c["fee"] < min_fee:
                match = False
                
        if max_fee is not None:
            if c["fee"] > max_fee:
                match = False
                
        if match == True:
            result.append(c)
            
    return result

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
            
    raise HTTPException(status_code=404, detail="Course not found")

@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):
    if course.name == "":
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be > 0")
    if course.fee < 0:
        raise HTTPException(status_code=400, detail="Fee must be >= 0")

    found_index = -1
    for i in range(len(courses)):
        if courses[i]["id"] == course_id:
            found_index = i
            break
            
    if found_index == -1:
        raise HTTPException(status_code=404, detail="Course not found")

    for c in courses:
        if c["code"] == course.code and c["id"] != course_id:
            raise HTTPException(status_code=400, detail="Course code already exists")

    updated_course = {
        "id": course_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses[found_index] = updated_course
    
    return updated_course

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    found_index = -1
    for i in range(len(courses)):
        if courses[i]["id"] == course_id:
            found_index = i
            break
            
    if found_index == -1:
        raise HTTPException(status_code=404, detail="Course not found")
        
    courses.pop(found_index)
    return {"message": "Deleted"}