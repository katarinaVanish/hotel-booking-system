
from concurrent import futures
import logging

import grpc

from app.infrastructure.grpc import payment_pb2_grpc
from app.infrastructure.grpc.payment_servicer import PaymentServicer


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    payment_pb2_grpc.add_PaymentServiceServicer_to_server(
        PaymentServicer(),
        server,
    )

    port = server.add_insecure_port("[::]:50052")

    if port == 0:
        raise RuntimeError("Could not bind gRPC server to port 50052")

    server.start()

    logger.info("Payment gRPC server started on port %s", port)

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("Stopping Payment gRPC server...")
        server.stop(grace=5)


if __name__ == "__main__":
    serve()
