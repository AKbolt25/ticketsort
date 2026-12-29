import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, StringConstraints

from . import ai, rules
from .schema import Triage

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient() as client:
        app.state.http = client
        yield


app = FastAPI(title="TicketSort", lifespan=lifespan)


class Ticket(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class Result(Triage):
    source: Literal["ai", "rules"]


@app.get("/")
def page():
    return FileResponse(Path(__file__).with_name("index.html"))


# shortcut: no login or rate limit, so keep this private or behind a proxy that limits calls when a paid API key is set.
@app.post("/api/triage")
async def triage(ticket: Ticket, request: Request) -> Result:
    try:
        result, source = await ai.classify(ticket.text, request.app.state.http), "ai"
    except ai.AiUnavailable as e:
        log.warning("AI not used (%s), falling back to rules", e)
        result, source = rules.classify(ticket.text), "rules"
    return Result(**result.model_dump(), source=source)
