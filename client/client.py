import grpc
from protos import model_pb2, model_pb2_grpc

def run():
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = model_pb2_grpc.PredictionServiceStub(channel)

        # Health
        health = stub.Health(model_pb2.HealthRequest())
        print("Health:", health)

        # Predict
        request = model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2])
        response = stub.Predict(request)
        print("Predict:", response)

if __name__ == "__main__":
    run()
