from fastapi import FastAPI, HTTPException
import psycopg2
import os
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
load_dotenv()


app = FastAPI()

origins = [
    "http://localhost:3000",
    "https://yourdomain.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows specific origins defined in the list above
    allow_credentials=False,  # Allows cookies, authorization headers, or TLS client certificates
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers (Authorization, Content-Type, etc.)
)

# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5432',
#     database = 'postgres',
#     user = 'postgres',
#     password = 'rishabh'
# )
connection = psycopg2.connect(os.getenv('DATABASE_URL'))

connection.autocommit = True

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None

#get all students
@app.get('/student')
def get_all_student():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM student')
    rows = cursor.fetchall()
    print(rows) #[(102, 'Elon', 'React'), (101, 'Steav Jobs', 'AI')] => this is we have 
    result = []
    for row in rows:    #row is a tuple (102, 'Elon', 'React') rows is a list of tuples [(102, 'Elon', 'React'), (101, 'Steav Jobs', 'AI')]
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    return result

    # [{'id': 102, 'name': 'Elon', 'course': 'React'}, {'id': 101, 'name': 'Steav Jobs', 'course': 'AI'}] => this is what we want to return
@app.get('/student/{id}')
def get_student(id: int):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM student WHERE id = %s', (id,))
            row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail='Student not found')
        
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
        raise HTTPException(status_code=404,detail='ID Not Found')

#create Student Record

@app.post('/student')
def create_student_record(student: Student ):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO student VALUES (%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()
        cursor.close()
        return {'detail': 'Student Record Successfully Inserted'}
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='ID Already Exist')

#Update Student Record
@app.put('/student/{id}')
def update_student_record(id : int, student : Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE student SET id=%s,name=%s,course=%s WHERE id=%s',(student.id,student.name,student.course,id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404,detail='Invalid ID')
        connection.commit()
        cursor.close()
        return HTTPException(status_code=200,detail='Record Updated Successfully')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail='New ID is Already exist')

#Partial Update
@app.patch('/student/{id}')
def partial_update(id: int,student: Student):
    cursor = connection.cursor()
    if(student.id != None):
        cursor.execute('UPDATE student SET id=%s WHERE id=%s',(student.id,id))
    if(student.name != None):
        cursor.execute('UPDATE student SET name=%s WHERE id=%s',(student.name,id))
    if(student.course != None):
        cursor.execute('UPDATE student SET course=%s WHERE id=%s',(student.course,id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404,detail='Invalid ID')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200,detail='Record Partially Updated')


@app.delete('/student/{id}')
def delete_student(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM student WHERE id = %s', (id,))

    if cursor.rowcount == 0:
        cursor.close()
        raise HTTPException(status_code=404, detail='Student not found')

    connection.commit()
    cursor.close()
    return {'detail': 'Student Record Successfully Deleted'}
    