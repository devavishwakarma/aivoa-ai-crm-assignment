from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models, schemas
from agent import summarize_text, generate_followup
from fastapi.middleware.cors import CORSMiddleware
from graph_agent import build_summarize_graph, build_followup_graph
from agent import detect_sentiment
from agent import extract_interaction
from agent import correct_interaction


sum_graph = build_summarize_graph()
follow_graph = build_followup_graph()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AIVOA CRM Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "Backend Running"}


@app.post("/interactions")
def create_interaction(data: schemas.InteractionCreate, db: Session = Depends(get_db)):
    new_data = models.Interaction(**data.dict())
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return new_data

@app.post("/ai/extract")
def ai_extract(data: schemas.TextInput):
    result = extract_interaction(data.text)
    return {"data": result}

@app.get("/interactions")
def get_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).all()


@app.post("/ai/summarize")
def ai_summary(data: schemas.TextInput):
    result = sum_graph.invoke({"text": data.text})
    return {"summary": result["result"]}

@app.post("/ai/followup")
def ai_followup(data: schemas.TextInput):
    result = follow_graph.invoke({"text": data.text})
    return {"followup": result["result"]} 

@app.post("/ai/sentiment")
def ai_sentiment(data: schemas.TextInput):
    result = detect_sentiment(data.text)
    return {"sentiment": result} 

@app.post("/ai/correct")
def ai_correct(data: schemas.CorrectionInput):
    result = correct_interaction(data.form, data.instruction)
    return {"data": result}

@app.put("/interactions/{item_id}")
def update_interaction(item_id: int, data: schemas.InteractionCreate, db: Session = Depends(get_db)):
    item = db.query(models.Interaction).filter(models.Interaction.id == item_id).first()

    if not item:
        return {"error": "Not found"}

    item.hcp_name = data.hcp_name
    item.interaction_type = data.interaction_type
    item.discussion = data.discussion
    item.sentiment = data.sentiment
    item.follow_up = data.follow_up

    db.commit()
    return {"message": "Updated successfully"}


@app.delete("/interactions/{item_id}")
def delete_interaction(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Interaction).filter(models.Interaction.id == item_id).first()

    if not item:
        return {"error": "Not found"}

    db.delete(item)
    db.commit()

    return {"message": "Deleted successfully"}