from contextlib import asynccontextmanager
import os
from pathlib import Path

import joblib
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictInt


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: StrictInt = Field(ge=18, le=100)
    monthly_spend: StrictFloat = Field(ge=0, le=10000, allow_inf_nan=False)


class PredictionResponse(BaseModel):
    label: StrictInt = Field(ge=0, le=1)
    positive_class_probability: StrictFloat = Field(ge=0, le=1)


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        model_path = Path(os.getenv("MODEL_PATH", "/srv/artifacts/model.joblib"))
        if not model_path.is_file():
            raise RuntimeError(f"Model artifact unavailable: {model_path}")
        # Only load a joblib file from a trusted source.
        model = joblib.load(model_path)
        if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
            raise RuntimeError("Model artifact lacks prediction methods")
        if list(model.classes_) != [0, 1]:
            raise RuntimeError("Model artifact has incompatible classes")
        app.state.model = model
        yield
        app.state.model = None

    app = FastAPI(lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, _error: RequestValidationError):
        # Do not echo raw input (including non-finite numbers) into JSON errors.
        return JSONResponse(status_code=422, content={"error": "invalid input"})

    @app.post("/predict", response_model=PredictionResponse)
    def predict(payload: PredictionRequest, request: Request) -> PredictionResponse:
        features = [{"age": payload.age, "monthly_spend": payload.monthly_spend}]
        model = request.app.state.model
        return PredictionResponse(
            label=int(model.predict(features)[0]),
            positive_class_probability=float(model.predict_proba(features)[0][1]),
        )

    return app


app = create_app()
