FROM python:3.11-slim
WORKDIR /srv
COPY requirements.txt /srv/requirements.txt
RUN python -m pip install --no-cache-dir -r /srv/requirements.txt
COPY app /srv/app
COPY tests /srv/tests
COPY contract.json /srv/contract.json
COPY artifacts/model.joblib /srv/artifacts/model.joblib
ENV MODEL_PATH=/srv/artifacts/model.joblib
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
