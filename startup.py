from fastapi import (FastAPI,
                     Request)
from orm_sessionmaker import SessionmakerForORM
from models import IMDB

app = FastAPI()
session =SessionmakerForORM().get_session()


@app.put('/insert-data/')
async def insert_data(request:Request):
    payload = await request.json() # postman insert data
    session_obj = session()
    for rec in payload:
        session_obj.add(IMDB(
            _id=rec.get('_id').get('$oid'),
            popularity=rec.get('99popularity'),
            director=rec.get('director'),
            genre=str(rec.get('genre')),
            imdb_score=rec.get('imdb_score'),
            name=rec.get('name'),
            awards_won=rec.get('awards_won'),
            runtime_minutes=rec.get('runtime_minutes')
        ))
        session_obj.commit()
    session_obj.close()

    return{'status': 'Data Inserted Sucessfully'}

@app.get("/get_data_all/")
def get_data_all():
    session_obj = session()
    data = session_obj.query(IMDB).all()
    session_obj.close()
    return data

@app.get("/get_data/{_id}")
def get_data(_id: str):
    session_obj = session()
    result = session_obj.query(IMDB).filter(IMDB._id).first()
    session_obj.close()

    if result:
        return result
    return {"error": "Movie not found"}

from fastapi import HTTPException

@app.post("/update_data/{_id}")
async def update_data(_id: str, request: Request):
    data_to_update = await request.json()
    session_obj = session()

    movie = session_obj.query(IMDB).filter(IMDB._id).first()

    if not movie:
        session_obj.close()
        raise HTTPException(status_code=404, detail="Movie not found")

    # Update only the provided fields
    for key, value in data_to_update.items():
        if hasattr(movie, key):
            setattr(movie, key, value)

    session_obj.commit()
    session_obj.close()

    return {"status": "Movie updated successfully"}

@app.delete("/delet_data/{_id}")
def delete_data(_id: str):
    session_obj = session()

    movie = session_obj.query(IMDB).filter(IMDB._id).first()

    if not movie:
        session_obj.close()
        return {"error": "Movie not found"}

    session_obj.delete(movie)
    session_obj.commit()
    session_obj.close()

    return {"status": "Movie deleted successfully"}

if __name__ == '__main__':
    app.run(debug=True)