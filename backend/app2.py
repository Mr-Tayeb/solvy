from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="../frontend")


@app.get("/")
def home(request: Request):

    name = "Tayeb"
    message = "Welcome to my FastAPI application!"

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "name": name,
            "message": message
        }
    )

@app.get("/solve")
def solve():
    return {"message" : "Exercise solved!"}