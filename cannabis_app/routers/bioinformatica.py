from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/bioinformatica", tags=["bioinformatica"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def index_bioinformatica(request: Request):
    return templates.TemplateResponse(request, "bioinformatica/index.html", {})
