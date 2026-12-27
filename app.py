from typing import Optional

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.web_service import load_and_filter

app = FastAPI(title='Арифмос')
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')


@app.api_route('/', methods=['GET', 'POST'], response_class=HTMLResponse)
async def index(
    request: Request,
    preset_file: str = Form('data/operations.json'),
    upload_file: Optional[UploadFile] = File(None),
    status: str = Form('ALL'),
    sort_order: str = Form('desc'),
    only_rub: Optional[str] = Form(None),
    keyword: str = Form(''),
) -> HTMLResponse:
    is_rub = only_rub == 'true'
    transactions, source_name = await load_and_filter(
        preset_file, upload_file, status, sort_order, is_rub, keyword
    )
    return templates.TemplateResponse(
        request=request,
        name='index.html',
        context={
            'transactions': transactions,
            'selected_preset': preset_file,
            'source_name': source_name,
            'status': status,
            'sort_order': sort_order,
            'only_rub': is_rub,
            'keyword': keyword,
        },
    )


if __name__ == '__main__':
    import uvicorn

    uvicorn.run('app:app', host='127.0.0.1', port=9000, reload=True)
