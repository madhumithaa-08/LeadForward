import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from agents.contextualizer import run_contextualizer
from agents.outreach import run_outreach
from agents.scout import run_scout
from clients.llm import LLMError
from clients.serpapi_client import SerpAPIError
from config import Settings
from models import (
    ContextRequest,
    ContextResponse,
    ErrorResponse,
    MentorIntake,
    OutreachRequest,
    OutreachResponse,
    ScoutRequest,
    ScoutResponse,
    SpeakerIntake,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = Settings()

app = FastAPI(title="LeadForward API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Global exception handlers (Task 7.4) ---


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Reformat Pydantic / FastAPI validation errors into {"error": "..."} format."""
    errors = exc.errors()
    missing = [e["loc"][-1] for e in errors if e["type"] == "missing"]
    if missing:
        msg = f"Missing required fields: {', '.join(str(f) for f in missing)}"
    else:
        msg = "; ".join(f"{e['loc'][-1]}: {e['msg']}" for e in errors)
    return JSONResponse(status_code=422, content={"error": msg})


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """Catch-all handler returning 500 with a generic error message."""
    logger.exception("Unexpected error")
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong. Please try again."},
    )


# --- Helper to resolve the discriminated union intake ---


def _resolve_intake(track: str, raw_intake: SpeakerIntake | MentorIntake) -> dict:
    """Convert the intake model to a plain dict."""
    return raw_intake.model_dump()


# --- Endpoints ---


@app.post("/api/scout", response_model=ScoutResponse, responses={422: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def scout_endpoint(body: ScoutRequest) -> ScoutResponse:
    """Scout Agent — search and extract profiles."""
    try:
        intake_dict = _resolve_intake(body.track.value, body.intake)
        profiles = await run_scout(body.track.value, intake_dict)
        return ScoutResponse(profiles=profiles)
    except SerpAPIError as exc:
        logger.error("SerpAPI error in /api/scout: %s", exc)
        return JSONResponse(
            status_code=502,
            content={"error": "Search service is temporarily unavailable. Please try again."},
        )
    except LLMError as exc:
        logger.error("LLM error in /api/scout: %s", exc)
        return JSONResponse(
            status_code=502,
            content={"error": "AI service is temporarily unavailable. Please try again."},
        )
    except Exception as exc:
        logger.exception("Unexpected error in /api/scout")
        return JSONResponse(
            status_code=500,
            content={"error": "Something went wrong. Please try again."},
        )


@app.post("/api/context", response_model=ContextResponse, responses={422: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def context_endpoint(body: ContextRequest) -> ContextResponse:
    """Contextualizer Agent — score and analyze profiles."""
    try:
        intake_dict = _resolve_intake(body.track.value, body.intake)
        results = await run_contextualizer(
            body.track.value, intake_dict, body.profiles
        )
        return ContextResponse(results=results)
    except LLMError as exc:
        logger.error("LLM error in /api/context: %s", exc)
        return JSONResponse(
            status_code=502,
            content={"error": "AI service is temporarily unavailable. Please try again."},
        )
    except Exception as exc:
        logger.exception("Unexpected error in /api/context")
        return JSONResponse(
            status_code=500,
            content={"error": "Something went wrong. Please try again."},
        )


@app.post("/api/outreach", response_model=OutreachResponse, responses={422: {"model": ErrorResponse}, 502: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def outreach_endpoint(body: OutreachRequest) -> OutreachResponse:
    """Outreach Agent — draft personalized messages."""
    try:
        intake_dict = _resolve_intake(body.track.value, body.intake)
        message = await run_outreach(body.track.value, intake_dict, body.profile)
        return OutreachResponse(message=message)
    except LLMError as exc:
        logger.error("LLM error in /api/outreach: %s", exc)
        return JSONResponse(
            status_code=502,
            content={"error": "AI service is temporarily unavailable. Please try again."},
        )
    except Exception as exc:
        logger.exception("Unexpected error in /api/outreach")
        return JSONResponse(
            status_code=500,
            content={"error": "Something went wrong. Please try again."},
        )
