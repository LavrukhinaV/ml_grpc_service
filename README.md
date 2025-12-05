# gRPC ML Service

Учебный gRPC-сервис для обслуживания ML-модели в Docker.

Сервис реализует два эндпоинта:
- **Health** — проверка работоспособности сервиса и версии модели
- **Predict** — получение предсказания и confidence от ML-модели

---

## Структура проекта

```text
ml_grpc_service/
 ├── protos/
 │    └── model.proto           # gRPC контракт (Health, Predict)
 ├── server/
 │    └── server.py             # gRPC-сервер + загрузка модели
 ├── client/
 │    └── client.py             # Python-клиент для локального тестирования
 ├── models/
 │    └── model.pkl             # обученная ML-модель
 ├── requirements.txt
 ├── Dockerfile
 ├── .dockerignore
 └── README.md
```

---

## gRPC-контракт
Файл `protos/model.proto описывает` сервис `mlservice.v1.PredictionService` с двумя методами:

* `Health(HealthRequest) -> HealthResponse`

* `Predict(PredictRequest) -> PredictResponse`

Код Python для gRPC сгенерирован командой:
```
python -m grpc_tools.protoc \
  -I=./protos \
  --python_out=./protos \
  --grpc_python_out=./protos \
  protos/model.proto
```

---

## Сборка и запуск Docker-контейнера
1. Сборка образа
```
docker build -t grpc-ml-service .
```
2. Запуск контейнера
```
docker run -p 50051:50051 grpc-ml-service
```
После этого gRPC-сервер доступен на `localhost:50051`.

---

## Проверка эндпоинтов через grpcurl
**Health**
```
grpcurl -plaintext \
  localhost:50051 \
  mlservice.v1.PredictionService.Health
```
Пример ответа:
```
{
  "status": "ok",
  "modelVersion": "v1.0.0"
}
```
**Predict**
```
grpcurl -plaintext \
  -proto protos/model.proto \
  -d '{"features":[5.1,3.5,1.4,0.2]}' \
  localhost:50051 \
  mlservice.v1.PredictionService.Predict
```
Пример ответа:
```
{
  "prediction": "0",
  "confidence": 0.98,
  "modelVersion": "v1.0.0"
}
```
**Проверка через Python-клиент**
```
python -m client.client
```
Пример вывода:
```
Health: status: "ok"
modelVersion: "v1.0.0"

Predict: prediction: "0"
confidence: 0.9815...
modelVersion: "v1.0.0"
```

---

## Скриншоты
1. Вызов `/health` через grpcurl:
![health](./screenshots/Health.png)

2. Вызов `/predict` через python -m client.client.
![predict](./screenshots/Predict.png)