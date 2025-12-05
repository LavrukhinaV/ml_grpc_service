import grpc
from concurrent import futures
import os
import pickle
import numpy as np

from protos import model_pb2, model_pb2_grpc
from grpc_reflection.v1alpha import reflection

MODEL_PATH = os.getenv("MODEL_PATH", "/app/models/model.pkl")
MODEL_VERSION = os.getenv("MODEL_VERSION", "v0.0.1")


class PredictionService(model_pb2_grpc.PredictionServiceServicer):
    def __init__(self):
        with open(MODEL_PATH, "rb") as f:
            self.model = pickle.load(f)

    def Health(self, request, context):
        return model_pb2.HealthResponse(
            status="ok",
            modelVersion=MODEL_VERSION
        )

    def Predict(self, request, context):
        features = np.array(request.features).reshape(1, -1)
        pred = self.model.predict(features)[0]

        if hasattr(self.model, "predict_proba"):
            conf = float(np.max(self.model.predict_proba(features)))
        else:
            conf = 1.0

        return model_pb2.PredictResponse(
            prediction=str(pred),
            confidence=conf,
            modelVersion=MODEL_VERSION
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=5))
    model_pb2_grpc.add_PredictionServiceServicer_to_server(PredictionService(), server)

    service_full_name = model_pb2.DESCRIPTOR.services_by_name['PredictionService'].full_name

    SERVICE_NAMES = (
        service_full_name,
        reflection.SERVICE_NAME,
    )

    reflection.enable_server_reflection(SERVICE_NAMES, server)

    server.add_insecure_port("[::]:50051")
    print(f"gRPC server started on port 50051, service={service_full_name}")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
