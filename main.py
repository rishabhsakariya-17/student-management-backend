from fastapi import FastAPI
import psycopg2

app = FastAPI()

connection = psycopg2.connect(
    host = 'localhost',
    port = '5432',
    database = 'postgres',
    user = 'postgres',
    password = 'rishabh'
)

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

